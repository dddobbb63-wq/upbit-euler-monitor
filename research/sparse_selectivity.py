"""Fixed post-selection sparse diagnostics; no refitting or production changes."""
from collections import Counter,defaultdict
from contextlib import closing
from hashlib import sha256
from math import fsum
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.label_quality import reconcile
from surge.native15_replay import covered
from surge.prebreakout_replay import restore_input,END
from surge.second_leg_replay import STEP,HOUR,DELAY
from surge.shadow_auto_eval import api,download,members
from surge.research_audit import compare
from surge.market import utc
from research.sparse_event_replay import DAYS,sparse_features,evaluate_market
from research.sparse_label_audit import verified_hours,observed_outcome,summarize

RUN=47282671927
ARTIFACT=15816348950
HEAD='c8475f0739ffbe54dd0669e3b1afe4bdd83df200'
DIGEST='d9ce2b598bec7e6ca8827e5af07ec32182e40839da555620d3bc0c8cb40c423c'
ARMS=('original','persistence','response','coverage','joint')
FIELDS=('observed_slots','base_slots','recent_slots','max_gap_slots','recent_min_to_base_median',
        'recent_concentration','recent_return','relative_turnover','close_vs_base_high','close_location',
        'hour_return','turnover')

def restore_prior(repo):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-9-sparse-event-replay'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/sparse-label-audit.yml'):
        raise ValueError('Unexpected prior run')
    _,z=download(repo,{'id':ARTIFACT,'name':'sparse-label-reconciliation'},run,rid,4*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Prior digest mismatch')
    return json.loads(members(z,{'summary.json':4*1024*1024})['summary.json'])

def describe(raw,parents,good,t):
    state,f=sparse_features(raw,parents,good,t)
    if state!='sparse_ready':raise ValueError('Selected sparse window not ready')
    seq=[raw[k] for k in range(t-2*HOUR,t,STEP) if k in raw]
    base=[b for b in seq if b.t<t-3*STEP];recent=[b for b in seq if b.t>=t-3*STEP]
    # Only observed prices; gaps counted, never filled with synthetic bars.
    slots=[t-2*HOUR-STEP]+[b.t for b in seq]+[t]
    gaps=max((b-a)//STEP-1 for a,b in zip(slots,slots[1:]))
    q=fsum(b.value for b in recent);ref=median(b.value for b in base)
    return {**f,'observed_slots':len(seq),'base_slots':len(base),'recent_slots':len(recent),
            'max_gap_slots':gaps,'recent_min_to_base_median':min(b.value for b in recent)/ref,
            'recent_concentration':max(b.value for b in recent)/q}

def screens(f):
    # Predeclared hypotheses, not thresholds fitted on the 150 outcomes.
    persistence=f['recent_min_to_base_median']>=1.5 and f['recent_concentration']<=.75
    response=f['recent_return']>=.005 and f['close_vs_base_high']>=-.01 and f['close_location']>=.6
    coverage=f['observed_slots']>=18 and f['max_gap_slots']<=3
    return {'original':True,'persistence':persistence,'response':response,
            'coverage':coverage,'joint':persistence and response and coverage}

def summarize_split(rows,expected):
    original=[r['outcome'] for r in rows]
    compare(expected,summarize(original))
    groups={}
    for k in ('positive','negative','unknown'):
        rr=[r for r in rows if ('unknown' if r['outcome']['positive'] is None else 'positive' if r['outcome']['positive'] else 'negative')==k]
        groups[k]={'count':len(rr),'medians':{f:median(r['features'][f] for r in rr) if rr else None for f in FIELDS}}
    arms={}
    for k in ARMS:
        keep=[r['outcome'] for r in rows if r['screens'][k]]
        drop=[r['outcome'] for r in rows if not r['screens'][k]]
        arms[k]={'retained':summarize(keep),'rejected':summarize(drop)}
    return {'feature_groups':groups,'arms':arms,'baseline_parity':True}

def evaluate(archive,markets,start,end,prior):
    out={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        rows=[]
        for m in markets:
            labels,good,_=reconcile(archive,m,'h1','m5',a,b)
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(archive.bars(m,'h1',a,b),archive.ranges(m,'h1'),HOUR)
            hours=verified_hours(raw,parents,good);trace={}
            evaluate_market(raw,parents,good,labels,a,b,trace)
            for t in trace['sparse_only']:
                f=describe(raw,parents,good,t)
                rows.append({'market':m,'cutoff':t,'features':f,'screens':screens(f),
                             'outcome':observed_outcome(raw,hours,t+DELAY)})
        if len({(r['market'],r['cutoff']) for r in rows})!=len(rows):raise ValueError('Duplicate selection')
        result=summarize_split(rows,prior['splits'][name]['reconciled_observed']['sparse_only'])
        out[name]={**result,'rows':rows}
        print('SPARSE_SELECTIVITY '+json.dumps({'split':name,**result},allow_nan=False),flush=True)
    return out

def main():
    root=Path('sparse-selectivity-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'source.sqlite3';markets,source=restore_input(repo,path);prior=restore_prior(repo)
        if source!=prior['source']:raise ValueError('Source mismatch')
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid database')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'sparse_selectivity_research_only','source':source,'splits':splits,'promotion_allowed':False,
            'logical_market_requests':0,'limitations':['Previously reviewed data, exploratory comparisons only.',
              'Filters applied to frozen original sparse selections, not a fresh strategy with replacement picks.',
              'Unsigned turnover is not signed buy flow; no actual historical tape or orderbook.',
              'Reported event precision and return coverage differ; unknowns retained, no actual fills.',
              'No independent holdout, causal attribution, optimization or automatic winner selection.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
