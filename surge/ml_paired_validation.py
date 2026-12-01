"""Paired calendar-block validation of a frozen logistic research candidate."""
import argparse
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
from random import Random

from surge.archive import read_only
from surge.backtest import DAY, K
from surge.ml_logistic import metadata, records, predict, fingerprint, write

BLOCK_DAYS=7
REPLICATES=2000
SEED=42028
MIN_DAYS=42
MIN_COHORTS=100
MIN_HITS=20
MIN_DAY_COVERAGE=.8
MIN_KNOWN_COVERAGE=.9
MARGIN=.002

def daily_pairs(db,spec,model):
    # Validation only. Same publication, same candidate pool and budget.
    daily=defaultdict(lambda:[0]*6)
    for _,group in groupby(records(db,'validation',spec),key=lambda r:r[0]):
        rows=list(group)
        if len({(r[2],r[3]) for r in rows})!=1:
            raise ValueError('Mixed publication cohort')
        if len(rows)<K:continue
        scored=[(r[1],predict(r[5],model),r[4],r[6]) for r in rows]
        if not all(math.isfinite(r[1]) for r in scored):
            raise ValueError('Invalid prediction')
        m=sorted(scored,key=lambda r:(-r[1],r[0]))[:K]
        b=sorted(scored,key=lambda r:(-r[2],r[0]))[:K]
        # Conservative paired bounds: shared unknown picks cancel exactly.
        mm={r[0]:r[3] for r in m};bb={r[0]:r[3] for r in b}
        mo=set(mm)-set(bb);bo=set(bb)-set(mm)
        delta=sum(mm[a]==1 for a in mo)-sum(bb[a]==1 for a in bo)
        lo=delta-sum(bb[a] is None for a in bo)
        hi=delta+sum(mm[a] is None for a in mo)
        d=daily[int(rows[0][2]//DAY)]
        values=(lo,hi,K,sum(r[3]==1 for r in m),sum(r[3]==1 for r in b),
                sum(r[3] is None for r in m)+sum(r[3] is None for r in b))
        for i,v in enumerate(values):d[i]+=v
    return dict(daily)

def quantile(v,p):
    s=sorted(v)
    i=(len(s)-1)*p
    a=int(i);b=min(a+1,len(s)-1)
    return s[a]+(i-a)*(s[b]-s[a])

def analyze(daily,start,end):
    if start%DAY or end%DAY or not start<end:
        raise ValueError('Whole UTC day validation bounds required')
    days=list(range(start//DAY,end//DAY))
    if any(d not in days for d in daily):
        raise ValueError('Day outside validation range')
    series=[daily.get(d,[0]*6) for d in days]
    totals=[sum(v[i] for v in series) for i in range(6)]
    lo,hi,n,mh,bh,unknown=totals
    observed=sum(v[2]>0 for v in series)
    coverage=observed/len(days)
    known=1-unknown/(2*n) if n else None
    result={'status':'insufficient_data','observed_days':observed,'calendar_days':len(days),
            'day_coverage':coverage,'cohorts':n//K,'selected_per_strategy':n,
            'model_hits':mh,'baseline_hits':bh,'known_selection_coverage':known,
            'paired_delta_bounds':[lo/n,hi/n] if n else None,'bootstrap_interval':None,
            'gate_pass':False}
    if (observed<MIN_DAYS or coverage<MIN_DAY_COVERAGE or n<K*MIN_COHORTS
            or min(mh,bh)<MIN_HITS or known is None or known<MIN_KNOWN_COVERAGE):
        return result
    # Resample consecutive calendar-day blocks. Empty days remain empty.
    # Preserve paired numerator/denominator and all intraday dependence.
    rng=Random(SEED);lower=[];upper=[]
    for _ in range(REPLICATES):
        sample=[]
        while len(sample)<len(series):
            i=rng.randrange(len(series)-BLOCK_DAYS+1)
            sample.extend(series[i:i+BLOCK_DAYS])
        sample=sample[:len(series)]
        den=sum(v[2] for v in sample)
        if den:
            lower.append(sum(v[0] for v in sample)/den)
            upper.append(sum(v[1] for v in sample)/den)
    if len(lower)<.99*REPLICATES:
        return result
    interval=[quantile(lower,.025),quantile(upper,.975)]
    passed=interval[0]>MARGIN and lo/n>MARGIN
    result.update(status='validation_gate_pass' if passed else 'validation_gate_not_passed',
                  bootstrap_interval=interval,gate_pass=passed)
    return result

def report(db,candidate,checksum):
    meta=metadata(db)
    if (candidate.get('status')!='frozen_research_candidate' or candidate.get('schema_version')!=1
        or candidate.get('dataset_sha256')!=checksum or candidate['target']!=meta['target']
        or candidate['transform']!=meta['transform']):
        raise ValueError('Candidate does not match dataset')
    model=candidate['model']
    if (len(model['weights'])!=len(meta['transform']['columns']) or
        not all(type(x) in (int,float) and math.isfinite(x) for x in [model['intercept'],*model['weights']])):
        raise ValueError('Invalid frozen model')
    bounds=meta['split_boundaries']
    # Exclude the 24h purge from expected day coverage.
    result=analyze(daily_pairs(db,meta['transform'],model),bounds['validation'],bounds['holdout']-DAY)
    result.update(schema_version=1,mode='validation_only_no_promotion',target=meta['target'],
                  settings={'block_days':BLOCK_DAYS,'replicates':REPLICATES,'seed':SEED,'min_days':MIN_DAYS,
                            'min_cohorts':MIN_COHORTS,'min_hits_each':MIN_HITS,'min_day_coverage':MIN_DAY_COVERAGE,
                            'min_known_coverage':MIN_KNOWN_COVERAGE,'min_delta':MARGIN},
                  limitations=['Approximate paired moving-block bootstrap, not guaranteed confidence coverage under nonstationarity.',
                    'Shared unknown picks cancel; exclusive unknown picks contribute conservative bounds.',
                    'Validation gate is not holdout evidence or a deployment decision; repeated model comparisons require correction.',
                    'No live scoring, no trading execution model, no portfolio return claim.'])
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.resolve() in (a.dataset.resolve(),a.model.resolve()):
        p.error('Separate output required')
    checksum=fingerprint(a.dataset)
    raw=a.model.read_bytes()
    with closing(read_only(a.dataset)) as db:
        db.execute('BEGIN')
        result=report(db,json.loads(raw),checksum)
    if fingerprint(a.dataset)!=checksum:raise ValueError('Dataset changed during validation')
    result.update(dataset_sha256=checksum,model_sha256=sha256(raw).hexdigest())
    write(a.output,result)
    print(json.dumps({'status':result['status'],'gate_pass':result['gate_pass']}))

if __name__=='__main__':main()
