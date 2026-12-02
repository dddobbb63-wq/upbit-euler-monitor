"""Paired time-grid replay of fixed and variable-duration continuation.

Use the exact retained 90-day research artifact, not a fresh API sample.
"""
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
from contextlib import closing

from surge.archive import read_only
from surge.event_dataset import Archive
from surge.market import utc,iso
from surge.shadow_auto_eval import api,download,members
from surge.second_leg_replay import verified,label,stats,HOUR,HORIZON,DELAY,STEP,DAY
from surge.continuation_research import candle_pattern
from surge.dynamic_continuation import dynamic_pattern,LOOKBACK
from surge.risk_comparison import scenarios,summarize as summarize_risk
from surge.continuation_events import event_grid,summarize_events

RUN_ID=46818679721
ARTIFACT_ID=15575375659
HEAD='105875a572a4b68d468e1388ea07d83103556084'
DIGEST='208eea51a9be7a04d45483cd16b31e6d7870ce0a8266d1bc48a51f0a5e90745b'
START='2026-09-03T05:00:00+00:00'
END='2026-12-02T05:00:00+00:00'
COHORTS={'hash_sample':['KRW-ARB','KRW-AVNT','KRW-BIGTIME','KRW-ESP','KRW-ETHFI','KRW-F','KRW-LINK','KRW-ORCA'],
         'known_cases':['KRW-BLEND','KRW-POD','KRW-UP2']}
STRATEGIES=('fixed_hourly','fixed_5m','dynamic_hourly_shared','dynamic_5m_shared','dynamic_5m_suffix')


def restore_input(repo,destination):
    repo_id=api(f'repos/{repo}')['id']
    run=api(f'repos/{repo}/actions/runs/{RUN_ID}')
    if (run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v9-7-second-leg-replay'
        or run['repository']['id']!=repo_id or run['head_repository']['id']!=repo_id
        or run['path'].split('@')[0]!='.github/workflows/second-leg-replay.yml'):
        raise ValueError('Unexpected original replay run')
    meta,z=download(repo,{'id':ARTIFACT_ID,'name':'second-leg-90d-research'},run,repo_id,32*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen artifact digest differs')
    raw=members(z,{'cohort.json':65536,'summary.json':1024*1024,'research.sqlite3':128*1024*1024})
    cohort=json.loads(raw['cohort.json'])
    if (cohort['cohorts']!=COHORTS or cohort['start_utc']!=START or cohort['end_utc']!=END):
        raise ValueError('Unexpected frozen cohort or time window')
    destination.write_bytes(raw['research.sqlite3'])
    return {'artifact_id':meta['id'],'sha256':DIGEST,'database_sha256':sha256(raw['research.sqlite3']).hexdigest()}


def suffix(bars,t):
    seq=[]
    for k in range(t-STEP,t-(LOOKBACK+1)*STEP,-STEP):
        if k not in bars:break
        seq.append(bars[k])
    return seq[::-1]


def signal_flags(fixed,dynamic,suffix_count,t):
    f=fixed['status']=='second_leg_research_watch'
    d=dynamic['status']=='second_leg_research_watch'
    return {'fixed_hourly':f and t%HOUR==0,'fixed_5m':f,
            'dynamic_hourly_shared':d and suffix_count>=12 and t%HOUR==0,
            'dynamic_5m_shared':d and suffix_count>=12,
            'dynamic_5m_suffix':d}


def evaluate(archive,markets,start,end):
    bounds=[start,start+(end-start)*3//(5*HOUR)*HOUR,
            start+(end-start)*4//(5*HOUR)*HOUR,end]
    parts=list(zip(('development','validation','holdout'),bounds,bounds[1:]))
    results={n:{'counts':Counter(),'signals':defaultdict(list),'raw':Counter(),
                'coverage':Counter(),'by_market':defaultdict(Counter),'until_exit':defaultdict(list),'policy_diff':Counter(),'risk_rows':[],'event_rows':[]} for n,_,_ in parts}
    for m in markets:
        bars,good,bad=verified(archive,m,start,end)
        for name,a,b in parts:
            r=results[name];next_allowed={k:a for k in STRATEGIES}
            decisions=range(a+LOOKBACK*STEP,b-HORIZON-DELAY+1,STEP)
            selected={k:[] for k in STRATEGIES}
            for t in decisions:
                seq=suffix(bars,t)
                fixed=candle_pattern(seq[-12:] if len(seq)>=12 else None,t)
                dyn=dynamic_pattern(seq,t)
                r['counts']['grid']+=1
                if len(seq)>=12:r['coverage']['fixed_ready']+=1
                if len(seq)>=3:r['coverage']['dynamic_ready']+=1
                flags=signal_flags(fixed,dyn,len(seq),t)
                for k,active in flags.items():
                    if not active:continue
                    r['raw'][k]+=1
                    if t<next_allowed[k]:continue
                    # Per-market cooldown applies even if outcome is missing.
                    # Equal fixed holding horizon avoids choosing exit time using labels.
                    next_allowed[k]=t+DELAY+HORIZON
                    selected[k].append(t)
                    conservative=label(bars,t+DELAY)
                    early=label(bars,t+DELAY,missing_policy='until_exit')
                    r['signals'][k].append(conservative)
                    r['until_exit'][k].append(early)
                    if conservative!=early:r['policy_diff'][k]+=1
                    if k=='dynamic_5m_shared':
                        r['risk_rows'].append(scenarios(bars,t+DELAY,seq,dyn))
                    r['by_market'][m][k]+=1
            r['event_rows'].append(event_grid(bars,decisions,selected))
    out={}
    for name,a,b in parts:
        r=results[name]
        out[name]={'start_utc':iso(a),'end_utc':iso(b),
            'grid_count':r['counts']['grid'],'coverage':dict(r['coverage']),
            'risk_comparison':summarize_risk(r['risk_rows']),
            'event_comparison':summarize_events(r['event_rows'],STRATEGIES),
            'strategies':{k:{'raw_signals':r['raw'][k],**stats(r['signals'][k]),
                            'markets_with_signals':sum(c[k]>0 for c in r['by_market'].values()),
                            'until_exit_policy':stats(r['until_exit'][k]),
                            'policy_difference_count':r['policy_diff'][k]}
                         for k in STRATEGIES},'by_market':{m:dict(c) for m,c in r['by_market'].items()}}
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('dynamic-replay-output'))
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'frozen.sqlite3'
        provenance=restore_input(os.environ['GITHUB_REPOSITORY'],path)
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid input database')
            archive=Archive(db);start=int(utc(START).timestamp());end=int(utc(END).timestamp())
            report={'mode':'retrospective_dynamic_pattern_research_only','input':provenance,
                    'cohorts':{k:evaluate(archive,ms,start,end) for k,ms in COHORTS.items()},
                    'promotion_allowed':False,'evaluation_core_version':'1.0',
                    'limitations':['Exact prior 90-day dataset reused after observing its failure; no independent new holdout.',
                                   'Same target, 5-minute delay and cost model; common 2-hour warmup and per-market cooldown.',
                                   'Hourly and 5-minute strategies have different decision grids; compare within grid for pattern effect.',
                                   'Shared strategies require 12 actual consecutive bars; suffix strategy can use 3-24 without filling.',
                                   'No historical warning/real-time liquidity or execution verification. Unknown outcomes remain unknown.',
                                   'Full-horizon primary results preserved; until-exit results separately reported on the same signals.',
                                   'Current-listed sample survivorship bias; known cases separate. No fitted thresholds or live promotion.']}
        (a.output/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
        for name,cohort in report['cohorts'].items():
            for split,values in cohort.items():
                print('DYNAMIC_REPLAY '+json.dumps({'cohort':name,'split':split,**values},allow_nan=False),flush=True)

if __name__=='__main__':main()
