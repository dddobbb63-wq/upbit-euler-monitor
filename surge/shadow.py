"""Frozen retrospective models and explicit research-only snapshot inference."""
import argparse
from contextlib import closing
from datetime import datetime,timezone
from hashlib import sha256
import json
import math
from pathlib import Path

from surge.archive import read_only
from surge.backtest import DAY,HOUR,K,first_open_after
from surge.market import utc
from surge.shadow_quality import quality,phase,price_check,dormant_watch
from surge.ml_logistic import fingerprint,write,predict
from surge.replay_dataset import MODE,FEATURES,REQUIRED,feature_row
from surge.replay_ml import load,support,ready,fit_spec,model_scores,vector,TARGET

TRAIN_END=1789603200 # 2026-09-17 UTC
DATASET_SHA='e39c5d8ed2d9249e8d6cf946bc7b170d681b3da7f5e33b273c399e1026900b16'
MIN_PRESENT=.7
MAX_CANDLE_LAG=90*60

def freeze(db,digest):
    meta={k:json.loads(v) for k,v in db.execute("SELECT key,value FROM metadata WHERE key IN ('mode','schema_version','start','end')")}
    if digest!=DATASET_SHA or meta.get('mode')!=MODE or meta.get('schema_version')!=1:
        raise ValueError('Unexpected research dataset')
    if not meta['start']<TRAIN_END-DAY<TRAIN_END<meta['end']:raise ValueError('Invalid training cutoff')
    train=load(db,TARGET,meta['start'],TRAIN_END-DAY)
    s=support(train)
    if not ready(s):raise ValueError('Insufficient training data')
    spec=fit_spec(train)
    if not spec:raise ValueError('Missing feature spec')
    _,models=model_scores(train,train[:1],spec)
    return {'schema_version':1,'mode':'frozen_shadow_research_only','target':TARGET,
            'dataset_sha256':digest,'train_end_exclusive':TRAIN_END-DAY,'training_support':s,
            'created_at_utc':datetime.now(timezone.utc).isoformat(),
            'feature_order':list(spec),'spec':spec,'models':models,
            'limitations':['Trained on retrospective candles only, with 24h embargo.',
                'No live eligibility or execution calibration; no trading signal or probability.',
                'Validation, final reserve and actual future outcomes not read during freezing.']}

def spec_for(candidate):
    if (candidate.get('schema_version')!=1 or candidate.get('mode')!='frozen_shadow_research_only'
        or candidate.get('target')!=TARGET or candidate.get('dataset_sha256')!=DATASET_SHA
        or candidate.get('train_end_exclusive')!=TRAIN_END-DAY):
        raise ValueError('Invalid frozen candidate provenance')
    keys=candidate['feature_order'];spec=candidate['spec']
    if not keys or len(set(keys))!=len(keys) or set(keys)!=set(spec) or not set(keys)<=set(FEATURES):
        raise ValueError('Invalid feature order')
    for v in spec.values():
        if len(v)!=2 or not all(type(x) in (int,float) and math.isfinite(x) for x in v) or v[1]<=0:
            raise ValueError('Invalid transform')
    return {k:spec[k] for k in keys}

def inputs(rows,spec):
    if not rows or len({r['market'] for r in rows})!=len(rows):raise ValueError('Missing or duplicate market')
    stamps={(r['as_of_utc'],r['available_at_utc']) for r in rows}
    if len(stamps)!=1:raise ValueError('Mixed snapshot')
    asof,available=next(iter(stamps));t=int(utc(asof).timestamp());a=utc(available).timestamp()
    if t%HOUR or not t<=a:raise ValueError('Invalid snapshot chronology')
    btc=next((r for r in rows if r['market']=='KRW-BTC'),None)
    def covered(r):
        return r is not None and all((r.get('data_quality') or {}).get(f,{}).get('unverified_intervals')==0 for f in REQUIRED)
    result=[];excluded={}
    for row in sorted(rows,key=lambda r:r['market']):
        m=row['market']
        if m in ('KRW-BTC','KRW-EUL'):continue
        if not m.startswith('KRW-') or row.get('signal_eligible') is not True:
            excluded[m]='not_live_eligible';continue
        if not covered(row) or not covered(btc):
            excluded[m]='unverified_candle_context';continue
        f=feature_row(row,t)
        if sum(f[k] is not None for k in spec)/len(spec)<MIN_PRESENT:
            excluded[m]='insufficient_model_features';continue
        base=row['score']
        if type(base) not in (float,int) or not math.isfinite(base) or not 0<=base<=100:
            raise ValueError('Invalid baseline score')
        result.append((m,base,vector((None,None,None,None,f),spec)))
    return t,a,result,excluded

def infer(candidate,rows,candidate_hash,source_hash,source_ref):
    import numpy as np
    import lightgbm as lgb
    import xgboost as xgb
    spec=spec_for(candidate)
    t,a,eligible,excluded=inputs(rows,spec)
    now=datetime.now(timezone.utc).timestamp()
    if a>now:raise ValueError('Future source')
    models=candidate['models']
    versions={'numpy':np.__version__,'lightgbm':lgb.__version__,'xgboost':xgb.__version__}
    if versions!=models['versions']:raise ValueError('Model runtime version mismatch')
    predictions=[]
    if len(eligible)>=K:
        x=np.array([v for _,_,v in eligible],dtype=np.float32)
        l=lgb.Booster(model_str=models['lightgbm']).predict(x,num_threads=1).tolist()
        booster=xgb.Booster(params={'nthread':1})
        booster.load_model(bytearray(models['xgboost'].encode()))
        z=booster.predict(xgb.DMatrix(x)).tolist()
        for (m,b,v),p,q in zip(eligible,l,z):
            s=predict(v,models['logistic'])
            if not all(math.isfinite(k) and 0<=k<=1 for k in (s,p,q)):raise ValueError('Invalid model score')
            predictions.append({'market':m,'baseline':b,'logistic':s,'lightgbm':p,'xgboost':q,'ensemble':(s+p+q)/3})
    rankings={n:[r['market'] for r in sorted(predictions,key=lambda r:(-r[n],r['market']))[:K]]
              for n in ('baseline','logistic','lightgbm','xgboost','ensemble')}
    finished=datetime.now(timezone.utc).timestamp()
    q=quality(rows,t,finished)
    return {'schema_version':1,'mode':'shadow_dry_run_only','target':TARGET,
            'status':'insufficient_candidates' if not predictions else 'stale_source' if finished-t>MAX_CANDLE_LAG else 'dry_run',
            'source_reference':source_ref,'source_sha256':source_hash,'candidate_sha256':candidate_hash,
            'as_of':t,'available_at':a,'inference_completed_at':finished,
            'candle_age_seconds':finished-t,'candidate_count':len(eligible),
            'exclusions':excluded,'rankings':rankings,'predictions':predictions,'quality':q,
            'dormant_diagnostics':{r['market']:dormant_watch(r) for r in rows if dormant_watch(r)['status']=='dormant_base_watch'},
            'phase_diagnostics':{r['market']:phase(r) for r in rows if r['market'] in {m for picks in rankings.values() for m in picks}},
            'limitations':['Dry run only: no prospective publication receipt or outcomes.',
                           'Scores are research rankings, not calibrated probabilities.',
                           'Same common eligible cohort; no change to live reports or alerts.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('freeze','dry-run','prospective'))
    p.add_argument('--dataset',type=Path)
    p.add_argument('--candidate',type=Path)
    p.add_argument('--snapshot',type=Path)
    p.add_argument('--source-ref')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.mode=='freeze':
        if not a.dataset or a.dataset.resolve()==a.output.resolve():p.error('Separate dataset required')
        d=fingerprint(a.dataset)
        with closing(read_only(a.dataset)) as db:
            db.execute('BEGIN');result=freeze(db,d)
        if fingerprint(a.dataset)!=d:raise ValueError('Source changed')
    else:
        if not a.candidate or not a.snapshot or not a.source_ref or len({a.candidate.resolve(),a.snapshot.resolve(),a.output.resolve()})!=3:
            p.error('Separate candidate, snapshot, output and source reference required')
        c=a.candidate.read_bytes();s=a.snapshot.read_bytes()
        result=infer(json.loads(c),json.loads(s),sha256(c).hexdigest(),sha256(s).hexdigest(),a.source_ref)
        if a.mode=='prospective':
            from surge.shadow_receipts import MODEL_SHA
            if result['candidate_sha256']!=MODEL_SHA:raise ValueError('Unexpected frozen model')
            result['mode']='shadow_prospective_research'
            if result['status']=='dry_run':
                result['status']='quality_blocked' if result['quality']['reasons'] else 'ready_for_receipt'
            if result['status']=='ready_for_receipt':
                from surge.v3_forward import freeze as freeze_v3
                result['v3_forward']=freeze_v3(json.loads(s))
            result['limitations']=['Research only; remote artifact creation time is the earliest admissible publication.',
                                   'No live alerts or calibrated probabilities; late reports excluded.']
    write(a.output,result)
    print(json.dumps({k:v for k,v in result.items() if k in ('mode','status','training_support','candidate_count','rankings','candle_age_seconds')},allow_nan=False))
if __name__=='__main__':main()
