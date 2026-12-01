"""Development-only feature audit of an isolated historical replay dataset."""
import argparse
from collections import Counter,defaultdict
from contextlib import closing
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import mean,median

from surge.archive import read_only
from surge.backtest import DAY,HOUR,TARGETS,REPLAY_DELAY,first_open_after
from surge.event_dataset import cluster
from surge.feature_comparison import auc
from surge.ml_logistic import fingerprint,write
from surge.replay_dataset import MODE,FEATURES

MIN_DAYS=30
MIN_MIXED_COHORTS=100
MIN_EPISODES=30
MIN_COVERAGE=.7

def audit(db,target,cutoff):
    if target not in TARGETS or TARGETS[target][1] is None:
        raise ValueError('Price-move target required')
    meta={k:json.loads(v) for k,v in db.execute(
        "SELECT key,value FROM metadata WHERE key IN ('schema_version','mode','start','end')")}
    if (meta.get('schema_version')!=1 or meta.get('mode')!=MODE
            or cutoff%DAY or not meta['start']+DAY<cutoff<=meta['end']-DAY):
        raise ValueError('Separate replay source and reserved future window required')
    # Fixed full-day embargo for every target. No held-out rows are fetched.
    train_end=cutoff-DAY
    sql="""SELECT s.as_of,s.market,s.simulated_decision,s.features,o.status,o.entry,o.exit
           FROM replay_samples s LEFT JOIN replay_outcomes o
           ON s.as_of=o.as_of AND s.market=o.market AND o.target=?
           WHERE s.candle_eligible=1 AND s.simulated_decision>=? AND s.simulated_decision<?
           ORDER BY s.as_of,s.market"""
    counts=Counter();episodes=defaultdict(list);days=set()
    results={k:{'present':Counter(),'auc_days':defaultdict(list),'diff_days':defaultdict(list),'cohorts':0} for k in FEATURES}
    for t,g in groupby(db.execute(sql,(target,meta['start'],train_end)),key=lambda r:r[0]):
        cohort=[]
        for _,m,pub,raw,status,entry,exit_ in g:
            if pub!=t+REPLAY_DELAY or not meta['start']<=t<train_end:
                raise ValueError('Invalid simulated chronology')
            if status not in ('positive','negative','unknown','pending',None):
                raise ValueError('Invalid label')
            counts[status or 'unknown']+=1
            if status not in ('positive','negative'):continue
            if entry!=first_open_after(pub) or not isinstance(exit_,(int,float)) or not entry<exit_<=pub+TARGETS[target][0]*HOUR:
                raise ValueError('Invalid label chronology')
            day=int(pub//DAY);days.add(day)
            if status=='positive':episodes[m].append((entry,exit_))
            f=json.loads(raw)
            if set(f)!=set(FEATURES):raise ValueError('Unexpected feature allowlist')
            for k,v in f.items():
                if v is not None and (type(v) not in (int,float) or not math.isfinite(v)):
                    raise ValueError('Invalid numeric feature')
            cohort.append((status,f))
        for k,d in results.items():
            p=[f[k] for s,f in cohort if s=='positive' and f[k] is not None]
            n=[f[k] for s,f in cohort if s=='negative' and f[k] is not None]
            d['present']['positive']+=len(p);d['present']['negative']+=len(n)
            if p and n:
                day=int((t+REPLAY_DELAY)//DAY)
                d['auc_days'][day].append(auc(p,n))
                d['diff_days'][day].append(median(p)-median(n))
                d['cohorts']+=1
    episode_count=sum(len(cluster(v)) for v in episodes.values())
    output={}
    for k,d in results.items():
        pc=d['present']['positive']/counts['positive'] if counts['positive'] else None
        nc=d['present']['negative']/counts['negative'] if counts['negative'] else None
        ready=(len(days)>=MIN_DAYS and episode_count>=MIN_EPISODES and d['cohorts']>=MIN_MIXED_COHORTS
               and pc is not None and nc is not None and min(pc,nc)>=MIN_COVERAGE)
        output[k]={'status':'descriptive_only' if ready else 'insufficient_data',
            'positive_coverage':pc,'negative_coverage':nc,'mixed_cohorts':d['cohorts'],
            'mixed_days':len(d['auc_days']),
            'matched_auc':mean(mean(v) for v in d['auc_days'].values()) if ready else None,
            'matched_median_difference':mean(mean(v) for v in d['diff_days'].values()) if ready else None}
    return {'schema_version':1,'mode':'retrospective_development_only','target':target,
        'status':'descriptive_only' if any(v['status']=='descriptive_only' for v in output.values()) else 'insufficient_data',
        'start':meta['start'],'training_end_exclusive':train_end,'reserved_start':cutoff,
        'reserved_end':meta['end'],'known_days':len(days),'counts':dict(counts),
        'positive_episode_count':episode_count,'features':output,
        'thresholds':{'min_known_days':MIN_DAYS,'min_mixed_cohorts':MIN_MIXED_COHORTS,'min_episodes':MIN_EPISODES,'min_coverage_per_class':MIN_COVERAGE},
        'limitations':['Retrospective development slice only; no reserved rows inspected.',
          'Matched AUC is equal day-weighted descriptive association, not prediction accuracy.',
          'Episodes are overlapping entry-to-hit clusters, not independent events.',
          'Fixed current-symbol cohort and historical candle revisions may bias results.',
          'No model selection, probability, live weights, or claim of prospective improvement.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--target',choices=TARGETS,default='4h_5pct')
    p.add_argument('--cutoff',type=int,required=True,help='UTC epoch seconds at midnight')
    a=p.parse_args()
    if not a.dataset.is_file() or a.dataset.resolve()==a.output.resolve():p.error('Distinct existing dataset required')
    digest=fingerprint(a.dataset)
    with closing(read_only(a.dataset)) as db:
        db.execute('BEGIN')
        result=audit(db,a.target,a.cutoff)
    if fingerprint(a.dataset)!=digest:raise ValueError('Source changed')
    result['dataset_sha256']=digest
    write(a.output,result)
    print(json.dumps({k:result[k] for k in ('status','counts','known_days','positive_episode_count')}))

if __name__=='__main__':main()
