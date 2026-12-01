"""Deterministic research-only logistic ranking; holdout is a separate operation."""
import argparse
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import K
from surge.ml_dataset import SCHEMA_VERSION, FEATURES, finite, transform, MIN_TRAIN_POS, MIN_TRAIN_NEG, MIN_TRAIN_DAYS

SEED=42027
MAX_ROWS=100000
EPOCHS=8
L2=.001
LR=.03

def sigmoid(x):
    if x>=0:
        return 1/(1+math.exp(-x))
    z=math.exp(x)
    return z/(1+z)

def predict(x,model):
    if len(x)!=len(model['weights']):
        raise ValueError('Feature dimension mismatch')
    return sigmoid(model['intercept']+sum(a*b for a,b in zip(x,model['weights'])))

def fit(rows,dimension):
    if not rows or dimension<1 or any(len(x)!=dimension or y not in (0,1) or not all(finite(v) for v in x) for x,y in rows):
        raise ValueError('Invalid training matrix')
    positives=sum(y for _,y in rows)
    if not 0<positives<len(rows):
        raise ValueError('Both classes required')
    model={'weights':[0.]*dimension,'intercept':math.log((positives+.5)/(len(rows)-positives+.5))}
    rng=Random(SEED)
    indices=list(range(len(rows)))
    for epoch in range(EPOCHS):
        rng.shuffle(indices)
        lr=LR/math.sqrt(epoch+1)
        w=model['weights']
        for i in indices:
            x,y=rows[i]
            err=predict(x,model)-y
            model['intercept']-=lr*err
            for j,v in enumerate(x):
                w[j]-=lr*(err*v+L2*w[j])
    if not all(finite(v) for v in [model['intercept'],*model['weights']]):
        raise ValueError('Nonfinite model')
    return model

def metadata(db):
    # Do not consume holdout outcome summary for training decisions.
    names=('schema_version','mode','target','status','transform','split_boundaries')
    meta={k:json.loads(v) for k,v in db.execute(
        'SELECT key,value FROM metadata WHERE key IN ('+','.join('?' for _ in names)+')',names)}
    if meta.get('schema_version')!=SCHEMA_VERSION or meta.get('mode')!='ml_research_only':
        raise ValueError('Unexpected ML dataset')
    spec=meta['transform']
    keys=list(spec['features'])
    if (not set(keys)<=set(FEATURES) or spec['columns']!=[c for k in keys for c in (k,k+'.missing')]
        or any(not finite(p['median']) or not finite(p['scale']) or p['scale']<=0
               for p in spec['features'].values())):
        raise ValueError('Invalid frozen transform')
    return meta

def records(db,split,spec,known_only=False):
    if split not in ('train','validation','holdout'):
        raise ValueError('Invalid split')
    sql="""SELECT s.as_of,s.market,s.published,s.reference,s.baseline,s.features,o.status,o.label,o.net_return
           FROM samples s LEFT JOIN outcomes o USING(as_of,market)
           WHERE s.split=?"""
    if known_only:sql+=" AND o.label IS NOT NULL"
    sql+=" ORDER BY s.as_of,s.market"
    for t,m,pub,ref,base,raw,status,y,net in db.execute(sql,(split,)):
        if not finite(pub) or not t<=pub or not ref or not finite(base) or not 0<=base<=100:
            raise ValueError('Invalid sample provenance')
        if status not in ('positive','negative','unknown','pending') or (
            y != (1 if status=='positive' else 0 if status=='negative' else None)):
            raise ValueError('Invalid outcome')
        if y is not None and not finite(net):
            raise ValueError('Known outcome missing return')
        yield t,m,pub,ref,base,transform(json.loads(raw),spec),y,net

def train_rows(db,spec):
    rng=Random(SEED)
    sample=[]
    n=0
    days=set()
    for _,_,pub,_,_,x,y,_ in records(db,'train',spec,True):
        n+=1
        days.add(int(pub//86400))
        if len(sample)<MAX_ROWS:sample.append((x,y))
        else:
            j=rng.randrange(n)
            if j<MAX_ROWS:sample[j]=(x,y)
    positives=sum(y for _,y in sample)
    return sample,{'known_rows':n,'sampled_rows':len(sample),'positive':positives,
                   'negative':len(sample)-positives,'days':len(days)}

def ap(rows):
    # Average precision, tie groups processed together, known outcomes only.
    positives=sum(y for _,y in rows)
    if not positives:return None
    tp=seen=0
    result=0.
    for _,g in groupby(sorted(rows,key=lambda r:-r[0]),key=lambda r:r[0]):
        v=list(g)
        p=sum(y for _,y in v)
        tp+=p;seen+=len(v)
        result+=p/positives*tp/seen
    return result

def evaluate(db,split,spec,model):
    totals={k:dict(hits=0,unknown=0,selected=0,known_net_sum=0.,known_net_count=0)
            for k in ('logistic','baseline','random')}
    known={k:[] for k in ('logistic','baseline')}
    brier=0.
    n_cohorts=0;skipped=0;days=set()
    for _,group in groupby(records(db,split,spec),key=lambda r:r[0]):
        cohort=list(group)
        if len({(r[2],r[3]) for r in cohort})!=1:
            raise ValueError('Mixed publication')
        if len(cohort)<K:
            skipped+=1;continue
        n_cohorts+=1;days.add(int(cohort[0][2]//86400))
        scored=[(r[1],predict(r[5],model),r[4],r[6],r[7]) for r in cohort]
        for _,p,b,y,_ in scored:
            if y is not None:
                known['logistic'].append((p,y));known['baseline'].append((b,y))
                brier+=(p-y)**2
        for name,idx in (('logistic',1),('baseline',2)):
            picks=sorted(scored,key=lambda r:(-r[idx],r[0]))[:K]
            t=totals[name]
            t['hits']+=sum(r[3]==1 for r in picks)
            t['unknown']+=sum(r[3] is None for r in picks)
            t['selected']+=K
            t['known_net_sum']+=sum(r[4] for r in picks if r[3] is not None)
            t['known_net_count']+=sum(r[3] is not None for r in picks)
        t=totals['random'];weight=K/len(scored)
        t['hits']+=weight*sum(r[3]==1 for r in scored)
        t['unknown']+=weight*sum(r[3] is None for r in scored)
        t['selected']+=K
        t['known_net_sum']+=weight*sum(r[4] for r in scored if r[3] is not None)
        t['known_net_count']+=weight*sum(r[3] is not None for r in scored)
    for t in totals.values():
        n=t['selected']
        t['precision_at_3_bounds']=[t['hits']/n,(t['hits']+t['unknown'])/n] if n else None
        t['mean_known_target_net_return']=t['known_net_sum']/t['known_net_count'] if t['known_net_count'] else None
    n=len(known['logistic'])
    return {'split':split,'cohorts':n_cohorts,'days':len(days),'skipped_small_cohorts':skipped,
            'known_classification_rows':n,'known_positive_rows':sum(y for _,y in known['logistic']),
            'average_precision_known_only':{k:ap(v) for k,v in known.items()},
            'raw_logistic_brier_known_only':brier/n if n else None,'ranking':totals,
            'limitations':['Unknown labels retained in top-three denominator; not confidence intervals.',
                           'Average precision and Brier are conditional on known outcomes only.',
                           'Mean target net return is not portfolio return; overlapping positions and execution not modeled.',
                           'Raw logistic outputs are not calibrated probabilities. No live promotion.']}

def train(db):
    meta=metadata(db)
    if meta['status']!='training_candidate':
        return {'status':'insufficient_training_data'}
    spec=meta['transform']
    rows,support=train_rows(db,spec)
    if support['positive']<MIN_TRAIN_POS or support['negative']<MIN_TRAIN_NEG or support['days']<MIN_TRAIN_DAYS:
        return {'status':'insufficient_training_data','support':support}
    model=fit(rows,len(spec['columns']))
    return {'status':'frozen_research_candidate','schema_version':1,'target':meta['target'],
            'transform':spec,'model':model,'support':support,
            'settings':{'seed':SEED,'epochs':EPOCHS,'l2':L2,'learning_rate':LR,'max_rows':MAX_ROWS},
            'validation':evaluate(db,'validation',spec,model)}

def fingerprint(path):
    if any(Path(str(path)+x).exists() for x in ('-wal','-shm','-journal')):
        raise ValueError('Close dataset and checkpoint before evaluation')
    h=sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        p=Path(tmp)/'output.json'
        p.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
        p.replace(path)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('train','holdout'))
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--model',type=Path)
    a=p.parse_args()
    if a.output.resolve()==a.dataset.resolve() or (a.model and a.output.resolve()==a.model.resolve()):
        p.error('Separate output required')
    if a.mode=='holdout' and not a.model:p.error('Frozen model required')
    if a.mode=='train' and a.model:p.error('Training does not accept a model')
    checksum=fingerprint(a.dataset)
    with closing(read_only(a.dataset)) as db:
        db.execute('BEGIN')
        if a.mode=='train':
            result=train(db)
            result['dataset_sha256']=checksum
        else:
            raw=a.model.read_bytes();candidate=json.loads(raw)
            meta=metadata(db)
            if (candidate.get('status')!='frozen_research_candidate' or candidate.get('schema_version')!=1
                or candidate.get('dataset_sha256')!=checksum or candidate['target']!=meta['target']
                or candidate['transform']!=meta['transform']):
                raise ValueError('Frozen candidate or dataset mismatch')
            result=evaluate(db,'holdout',candidate['transform'],candidate['model'])
            result.update(status='holdout_research_only',target=meta['target'],
                          dataset_sha256=checksum,model_sha256=sha256(raw).hexdigest())
    if fingerprint(a.dataset)!=checksum:raise ValueError('Dataset changed during evaluation')
    write(a.output,result)
    print(json.dumps({'status':result['status']}))

if __name__=='__main__':main()
