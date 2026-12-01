"""Leakage-guarded walk-forward regime ranking on confirmed Surge observations."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from itertools import groupby
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import DAY, HOUR, TARGETS, K
from surge.event_dataset import VERSION
from surge.feature_comparison import features
from surge.scoring import WEIGHTS, apply_weights

VARIANTS = {
    'baseline': WEIGHTS,
    'compression': dict(WEIGHTS, volume=22, trend=18, compression=20),
    'trend': dict(WEIGHTS, volume=22, trend=25, compression=13),
    'flow': dict(WEIGHTS, volume=22, trend=15, accumulation=28),
    'relative': dict(WEIGHTS, volume=20, trend=15, relative=20),
}
REGIMES=('risk_on','risk_off','quiet','mixed','unknown')
TRAIN_DAYS=30
TEST_DAYS=7
EMBARGO=DAY
MIN_COHORTS=100
MIN_DAYS=10
MIN_HITS=20
MARGIN=.002


def numeric(v):
    return type(v) in (int,float) and math.isfinite(v)


def regime(rows):
    # Include observed ineligible altcoins in breadth; no future membership.
    btc=next((f for market,f in rows if market=='KRW-BTC'),None)
    if btc is None:
        return 'unknown'
    ret=features(btc)['h4.return_1']
    alts=[features(f)['h1.return_1'] for market,f in rows if market not in ('KRW-BTC','KRW-EUL')]
    valid=[v for v in alts if v is not None]
    if ret is None or len(valid)<30 or len(valid)<.7*len(alts):
        return 'unknown'
    breadth=sum(v>0 for v in valid)/len(valid)
    if ret>=.01 and breadth>=.6: return 'risk_on'
    if ret<=-.01 and breadth<=.4: return 'risk_off'
    if abs(ret)<.005 and .4<=breadth<=.6: return 'quiet'
    return 'mixed'


def scores(row):
    base=row.get('score')
    penalty=row.get('risk_penalty')
    c=row.get('components') or {}
    if not numeric(base) or not numeric(penalty) or not 0<=base<=100 or not 0<=penalty<=100:
        return None
    if set(c)!=set(WEIGHTS) or any(not numeric(v) or not 0<=v<=1 for v in c.values()):
        return None
    return {'baseline':base,**{name:round(max(0,apply_weights(c,w)[0]-penalty),2)
            for name,w in VARIANTS.items() if name!='baseline'}}


def counts(picks):
    return (sum(p[2]=='positive' for p in picks),sum(p[2] in ('unknown','pending') for p in picks),len(picks))


def cohort_metrics(rows):
    result={}
    for name in VARIANTS:
        picks=sorted(rows,key=lambda r:(-r[1][name],r[0]))[:K]
        result[name]=counts(picks)
    n=len(rows)
    result['random']=(K*sum(r[2]=='positive' for r in rows)/n,
                      K*sum(r[2] in ('unknown','pending') for r in rows)/n,K)
    return result


def load(db,target):
    sql="""SELECT o.as_of,o.market,o.published,o.available,o.reference,o.features,l.status
        FROM observations o LEFT JOIN labels l ON o.market=l.market AND o.as_of=l.as_of AND l.target=?
        ORDER BY o.as_of,o.market"""
    cohorts=[]
    exclusions=Counter()
    for t,group in groupby(db.execute(sql,(target,)),key=lambda r:r[0]):
        rows=list(group)
        refs={(r[2],r[4]) for r in rows}
        if len(refs)!=1: raise ValueError('Mixed publication cohort')
        pub,ref=next(iter(refs))
        if not numeric(pub) or not ref or any(not numeric(r[3]) or not t<=r[3]<=pub for r in rows):
            raise ValueError('Invalid publication chronology')
        parsed=[(r[1],json.loads(r[5]),r[6]) for r in rows]
        reg=regime([(m,f) for m,f,_ in parsed])
        candidates=[]
        for market,f,status in parsed:
            if market in ('KRW-BTC','KRW-EUL') or f.get('signal_eligible') is not True:
                continue
            s=scores(f)
            if s is None:
                exclusions['invalid_score_or_components']+=1
                continue
            if status not in ('positive','negative','unknown','pending',None):
                raise ValueError('Invalid label status')
            candidates.append((market,s,status or 'unknown'))
        if len(candidates)<K:
            exclusions['insufficient_candidates']+=1
            continue
        cohorts.append((pub,reg,cohort_metrics(candidates)))
    return sorted(cohorts,key=lambda c:c[0]),dict(exclusions)


def total(rows,name):
    return tuple(map(sum,zip(*(r[2][name] for r in rows)))) if rows else (0,0,0)


def summary(c):
    h,u,n=c
    return {'hits':h,'unknown':u,'selected':n,
            'precision_bounds':[h/n,(h+u)/n] if n else None}


def choose(rows,reg):
    group=[r for r in rows if r[1]==reg]
    base=total(group,'baseline')
    if reg=='unknown' or len(group)<MIN_COHORTS or len({int(r[0]//DAY) for r in group})<MIN_DAYS:
        return 'baseline'
    if base[0]<MIN_HITS:
        return 'baseline'
    upper=(base[0]+base[1])/base[2]
    selected='baseline'
    best=upper+MARGIN
    for name in VARIANTS:
        if name=='baseline':continue
        h,u,n=total(group,name)
        lower=h/n
        if h>=MIN_HITS and lower>best:
            selected,best=name,lower
    return selected


def evaluate(cohorts,start,end):
    # Full, disjoint test weeks. All training horizons mature before test.
    first=(math.ceil(start/DAY)+TRAIN_DAYS)*DAY
    folds=[]
    overall={n:[0,0,0] for n in ('baseline','adaptive','random')}
    by_regime={reg:{n:[0,0,0] for n in overall} for reg in REGIMES}
    for test_start in range(first,int(end)-TEST_DAYS*DAY-EMBARGO+1,TEST_DAYS*DAY):
        test_end=test_start+TEST_DAYS*DAY
        train=[r for r in cohorts if test_start-TRAIN_DAYS*DAY<=r[0]<=test_start-EMBARGO]
        test=[r for r in cohorts if test_start<=r[0]<test_end]
        policy={reg:choose(train,reg) for reg in REGIMES}
        stats={n:[0,0,0] for n in overall}
        for pub,reg,values in test:
            for n,key in [('baseline','baseline'),('adaptive',policy[reg]),('random','random')]:
                for i,v in enumerate(values[key]):
                    stats[n][i]+=v
                    overall[n][i]+=v
                    by_regime[reg][n][i]+=v
        folds.append({'test_start':test_start,'test_end':test_end,'train_cutoff':test_start-EMBARGO,
                      'training_cohorts':len(train),'test_cohorts':len(test),'policy':policy,
                      'metrics':{n:summary(v) for n,v in stats.items()}})
    return {'folds':folds,'metrics':{n:summary(v) for n,v in overall.items()},
            'regime_metrics':{reg:{n:summary(v) for n,v in values.items()} for reg,values in by_regime.items()}}


def report(source,target):
    if target not in TARGETS or not source.is_file():
        raise ValueError('Valid target and existing dataset required')
    with closing(read_only(source)) as db:
        db.execute('BEGIN')
        meta={k:json.loads(v) for k,v in db.execute('SELECT key,value FROM metadata')}
        if meta.get('schema_version')!=VERSION or meta.get('mode')!='research_only_confirmed_git_push':
            raise ValueError('Unexpected dataset')
        rows,excluded=load(db,target)
        result=evaluate(rows,meta['start'],meta['end'])
    result.update(schema_version=1,mode='walk_forward_research_only',target=target,
                  status='descriptive_only' if result['metrics']['baseline']['selected'] else 'insufficient_data',
                  source_start=meta['start'],source_end=meta['end'],cohorts=len(rows),excluded=excluded,
                  configuration={'train_days':TRAIN_DAYS,'test_days':TEST_DAYS,'embargo_hours':24,'k':K,
                  'minimum_training_cohorts':MIN_COHORTS,'minimum_training_days':MIN_DAYS,
                  'minimum_training_hits':MIN_HITS,'minimum_precision_margin':MARGIN,'variants':VARIANTS},
                  limitations=['Fixed regime thresholds and variants chosen before evaluation, not optimized on test.',
                    'BTC 4h return and contemporaneous altcoin 1h breadth; unknown regime falls back to baseline.',
                    'Complete component scores required for matched comparisons; excluded rows counted.',
                    'Unknown outcomes stay in selected denominator; bounds are not confidence intervals.',
                    'Same top K budget, same cohorts, same candidate sets; no transaction execution model.',
                    'Repeated market-hour targets and adjacent folds may be dependent. No automatic promotion.',
                    'This is retrospective analysis of confirmed publications; a future untouched holdout is still required.'])
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('research/event_dataset.sqlite3'))
    p.add_argument('--target',choices=TARGETS,default='4h_5pct')
    p.add_argument('--output',type=Path,default=Path('research/walk_forward.json'))
    a=p.parse_args()
    if a.dataset.resolve()==a.output.resolve(): p.error('Output must differ from dataset')
    result=report(a.dataset,a.target)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as tmp:
        path=Path(tmp)/'report.json'
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        path.replace(a.output)
    print(json.dumps({'status':result['status'],'folds':len(result['folds']),'metrics':result['metrics']}))

if __name__=='__main__':main()
