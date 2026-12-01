"""Fixed retrospective ML comparison; never reads the reserved final period."""
import argparse
from collections import Counter,defaultdict
from contextlib import closing
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import median

from surge.archive import read_only
from surge.backtest import DAY,HOUR,K,TARGETS,REPLAY_DELAY,first_open_after
from surge.event_dataset import cluster
from surge.ml_logistic import fit,predict,ap,fingerprint,write
from surge.replay_dataset import MODE,FEATURES
from surge.ml_dataset import stamp

SEED=42027
MIN_POS=100
MIN_EPISODES=30
MIN_DAYS=30
MIN_COVERAGE=.7
TARGET='4h_5pct'

def load(db,target,start,end):
    # Explicitly limit the SQL query to the requested time window.
    rows=[]
    sql="""SELECT s.as_of,s.market,s.simulated_decision,s.baseline,s.features,
           o.status,o.entry,o.exit,o.net_return FROM replay_samples s
           LEFT JOIN replay_outcomes o ON s.as_of=o.as_of AND s.market=o.market AND o.target=?
           WHERE s.candle_eligible=1 AND s.simulated_decision>=? AND s.simulated_decision<?
           ORDER BY s.as_of,s.market"""
    for t,m,pub,base,raw,status,entry,exit_,net in db.execute(sql,(target,start,end)):
        if pub!=t+REPLAY_DELAY or not math.isfinite(base) or not 0<=base<=100:
            raise ValueError('Invalid replay chronology or baseline')
        f=json.loads(raw)
        if set(f)!=set(FEATURES) or any(v is not None and (type(v) not in (int,float) or not math.isfinite(v)) for v in f.values()):
            raise ValueError('Invalid feature allowlist')
        if status not in ('positive','negative','pending','unknown',None):
            raise ValueError('Invalid status')
        y=1 if status=='positive' else 0 if status=='negative' else None
        if y is not None and (entry!=first_open_after(pub) or not isinstance(exit_,(int,float))
            or not entry<exit_<=pub+TARGETS[target][0]*HOUR or not isinstance(net,(int,float)) or not math.isfinite(net)):
            raise ValueError('Invalid outcome')
        rows.append((t,m,pub,base,f,y,entry,exit_,net))
    return rows

def support(rows):
    known=[r for r in rows if r[5] is not None]
    ep=defaultdict(list)
    for r in known:
        if r[5]:ep[r[1]].append((r[6],r[7]))
    p=sum(r[5] for r in known)
    return {'positive':p,'negative':len(known)-p,'unknown':len(rows)-len(known),
            'days':len({r[2]//DAY for r in known}),'episodes':sum(len(cluster(v)) for v in ep.values())}

def ready(s):
    return s['positive']>=MIN_POS and s['negative']>=MIN_POS and s['days']>=MIN_DAYS and s['episodes']>=MIN_EPISODES

def fit_spec(rows):
    known=[r for r in rows if r[5] is not None]
    spec={}
    for k in FEATURES:
        values=[r[4][k] for r in known if r[4][k] is not None]
        if known and all(sum(r[4][k] is not None for r in known if r[5]==y) >= MIN_COVERAGE * sum(r[5]==y for r in known) for y in (0,1)) and values:
            med=median(values)
            spec[k]=(med,median(abs(x-med) for x in values) or 1.)
    return spec

def vector(row,spec):
    x=[]
    for k,(med,scale) in spec.items():
        v=row[4][k]
        x.extend((0. if v is None else max(-20.,min(20.,(v-med)/scale)),float(v is None)))
    return x

def model_scores(train,other,spec):
    import numpy as np
    import lightgbm as lgb
    import xgboost as xgb
    known=[r for r in train if r[5] is not None]
    xs=np.array([vector(r,spec) for r in known],dtype=np.float32)
    ys=np.array([r[5] for r in known],dtype=np.int32)
    vs=np.array([vector(r,spec) for r in other],dtype=np.float32)
    if not len(vs):return {},{}
    logistic=fit([(vector(r,spec),r[5]) for r in known],len(spec)*2)
    result={'logistic':[predict(vector(r,spec),logistic) for r in other]}
    def light(x,z):
        params={'objective':'binary','verbosity':-1,'learning_rate':.05,'num_leaves':15,
                'max_depth':4,'min_data_in_leaf':50,'lambda_l2':2.,'num_threads':1,
                'seed':SEED,'deterministic':True,'force_col_wise':True}
        model=lgb.train(params,lgb.Dataset(x,label=ys),num_boost_round=100)
        return model.predict(z).tolist(),model.model_to_string()
    result['lightgbm'],lgb_model=light(xs,vs)
    booster=xgb.train({'objective':'binary:logistic','eta':.05,'max_depth':3,'min_child_weight':5,
                      'lambda':2.,'tree_method':'hist','nthread':1,'seed':SEED,'verbosity':0},
                      xgb.DMatrix(xs,label=ys),num_boost_round=100)
    result['xgboost']=booster.predict(xgb.DMatrix(vs)).tolist()
    result['ensemble']=[sum(z)/3 for z in zip(result['logistic'],result['lightgbm'],result['xgboost'])]
    # Predeclared ablations: fit again without each family; no test-time permutation.
    for name,drop in [('no_components',lambda k:k.startswith('component.')),
                      ('no_short_frames',lambda k:k.startswith(('m15.','h1.'))),
                      ('no_long_frames',lambda k:k.startswith(('h4.','day.')))]:
        idx=[j for i,k in enumerate(spec) if not drop(k) for j in (2*i,2*i+1)]
        if idx and len(idx)<xs.shape[1]:
            result['lightgbm_'+name],_=light(xs[:,idx],vs[:,idx])
    models={'logistic':logistic,'lightgbm':lgb_model,'xgboost':booster.save_raw(raw_format='json').decode(),
            'versions':{'numpy':np.__version__,'lightgbm':lgb.__version__,'xgboost':xgb.__version__}}
    return result,models

def metrics(rows,scores):
    if len(rows)!=len(scores) or any(not math.isfinite(p) for p in scores):
        raise ValueError('Invalid prediction vector')
    selected=hits=unknown=positive=negative=fp=cohorts=0
    all_episodes=defaultdict(list); detected_episodes=defaultdict(list)
    days=set()
    returns=[];leads=[];pairs=[]
    for _,group in groupby(zip(rows,scores),key=lambda p:p[0][0]):
        g=list(group)
        if len(g)<K:continue
        cohorts+=1
        days.add(int(g[0][0][2]//DAY))
        for r,p in g:
            if r[5]==1:all_episodes[r[1]].append((r[6],r[7]))
        picks=sorted(g,key=lambda p:(-p[1],p[0][1]))[:K]
        positive+=sum(r[5]==1 for r,p in g)
        negative+=sum(r[5]==0 for r,p in g)
        pairs.extend((p,r[5]) for r,p in g if r[5] is not None)
        selected+=K
        for r,p in picks:
            if r[5] is None:unknown+=1
            else:
                returns.append(r[8])
                if r[5]:
                    hits+=1
                    detected_episodes[r[1]].append((r[6],r[7]))
                    leads.append(max(0,r[7]-900-r[2])/60)
                else:fp+=1
    episodes=detected=0
    for market,windows in all_episodes.items():
        for start,first,last,n in cluster(windows):
            episodes+=1
            detected+=any(start<=entry<last and hit<=last for entry,hit in detected_episodes[market])
    return {'cohorts':cohorts,'days':len(days),'selected':selected,'hits':hits,'unknown':unknown,
            'positive_episode_count':episodes,'detected_episode_count':detected,
            'episode_recall':detected/episodes if episodes else None,
            'precision_bounds':[hits/selected,(hits+unknown)/selected] if selected else None,
            'recall_known_opportunities':hits/positive if positive else None,
            'false_positive_rate_known':fp/negative if negative else None,
            'average_precision_known':ap(pairs),'mean_known_target_net_return':sum(returns)/len(returns) if returns else None,
            'median_conservative_lead_minutes':median(leads) if leads else None}

def random_metrics(rows):
    n=h=u=0
    for _,g in groupby(rows,key=lambda r:r[0]):
        a=list(g)
        if len(a)<K:continue
        n+=K
        h+=K*sum(r[5]==1 for r in a)/len(a)
        u+=K*sum(r[5] is None for r in a)/len(a)
    return {'selected':n,'expected_hits':h,'precision_bounds':[h/n,(h+u)/n] if n else None}

def calibrate(pairs):
    # Monotone Platt scaling on separate calibration observations only.
    if sum(y for p,y in pairs)<30 or sum(1-y for p,y in pairs)<30:return None
    from scipy.optimize import minimize
    import numpy as np
    p=np.clip(np.array([p for p,y in pairs]),1e-6,1-1e-6)
    z=np.log(p/(1-p));y=np.array([y for p,y in pairs])
    def loss(w):
        a=w[0]*z+w[1]
        return float(np.mean(np.logaddexp(0,a)-y*a)+.001*(w[0]-1)**2)
    result=minimize(loss,[1.,0.],bounds=[(.001,10.),(-20.,20.)],method='L-BFGS-B')
    return result.x.tolist() if result.success and all(math.isfinite(x) for x in result.x) else None

def brier(rows,scores,cal=None):
    from surge.ml_logistic import sigmoid
    v=[]
    for r,p in zip(rows,scores):
        if r[5] is None:continue
        if cal is not None:
            p=max(1e-6,min(1-1e-6,p))
            p=sigmoid(cal[0]*math.log(p/(1-p))+cal[1])
        v.append((p-r[5])**2)
    return sum(v)/len(v) if v else None

def report(db,target,train_end,cal_end,validation_end,candles=None):
    meta={k:json.loads(v) for k,v in db.execute("SELECT key,value FROM metadata WHERE key IN ('mode','schema_version','start','end')")}
    if meta.get('mode')!=MODE or meta.get('schema_version')!=1 or target not in TARGETS or TARGETS[target][1] is None:
        raise ValueError('Expected isolated retrospective price-move dataset')
    start=meta['start'];end=meta['end']
    if not start<train_end<cal_end<validation_end<end or any(x%DAY for x in (start,train_end,cal_end,validation_end,end)):
        raise ValueError('Invalid day-aligned partitions')
    if min(train_end-start,cal_end-train_end,validation_end-cal_end,end-validation_end)<=DAY:
        raise ValueError('Each partition must exceed 24h')
    train=load(db,target,start,train_end-DAY)
    s=support(train)
    output={'schema_version':1,'mode':'retrospective_ml_validation_only','target':target,
            'train_support':s,'boundaries':{'start':start,'train_end':train_end,'calibration_end':cal_end,
              'validation_end':validation_end,'reserve_end':end},'status':'insufficient_training_data',
            'limitations':['Retrospective current-symbol cohort; not verified live performance.',
              'No reserved outcome rows read; earlier aggregate whole-period labels were visible.',
              'Fixed hyperparameters and ablations; validation comparisons descriptive, no promotion.',
              'Unknowns retained in precision denominator; other metrics known-only.',
              'Opportunity recall counts repeated windows; episode recall counts overlapping clusters within comparable cohorts only. Target net return is not portfolio P&L.',
              'Calibration estimates not validated live probabilities; no cross-exchange or onchain inputs.']}
    if not ready(s):return output
    spec=fit_spec(train)
    if not spec:return output
    cal=load(db,target,train_end,cal_end-DAY)
    val=load(db,target,cal_end,validation_end-DAY)
    if not val:
        output['status']='insufficient_validation_data'
        return output
    scores,models=model_scores(train,cal+val,spec)
    result={'baseline':metrics(val,[r[3] for r in val]),'random':random_metrics(val)}
    for name,values in scores.items():
        cv=values[:len(cal)];vv=values[len(cal):]
        m=metrics(val,vv)
        if name in ('logistic','lightgbm','xgboost','ensemble'):
            c=calibrate([(p,r[5]) for p,r in zip(cv,cal) if r[5] is not None])
            m.update(calibration=c,raw_brier=brier(val,vv),calibrated_brier=brier(val,vv,c) if c else None)
        result[name]=m
        if m['precision_bounds'] and result['random']['precision_bounds'] and result['random']['precision_bounds'][0]>0:
            m['lift_lower_vs_random_expected_known_hits']=m['precision_bounds'][0]/result['random']['precision_bounds'][0]
    from surge.selective_alerts import compare
    output['selective_alerts']=compare(cal,val,{n:v[:len(cal)] for n,v in scores.items()},
                                            {n:v[len(cal):] for n,v in scores.items()})
    from surge.dual_return import compare as dual_compare
    output['dual_return']=dual_compare(train,cal,val,spec,{n:v[:len(cal)] for n,v in scores.items()},
                                        {n:v[len(cal):] for n,v in scores.items()})
    if candles is not None:
        from surge.replay_regime import context,compare as regime_compare
        ctx=context(db,candles,cal_end,validation_end-DAY)
        output['regime_audit']=regime_compare(val,{n:v[len(cal):] for n,v in scores.items()},ctx)
    output.update(status='descriptive_validation_only',calibration_support=support(cal),
                  validation_support=support(val),feature_count=len(spec),metrics=result,versions=models['versions'])
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--candles',type=Path,help='Verified separate retrospective candle archive')
    p.add_argument('--target',choices=TARGETS,default=TARGET)
    for k in ('train-end','cal-end','validation-end'):p.add_argument('--'+k,type=stamp,required=True)
    a=p.parse_args()
    if a.dataset.resolve()==a.output.resolve():p.error('Separate output required')
    digest=fingerprint(a.dataset)
    from contextlib import ExitStack
    with ExitStack() as stack:
        db=stack.enter_context(closing(read_only(a.dataset)))
        db.execute('BEGIN')
        candles=None
        if a.candles:
            if a.candles.resolve() in (a.dataset.resolve(),a.output.resolve()):p.error('Separate candle archive required')
            candles=stack.enter_context(closing(read_only(a.candles)))
            candles.execute('BEGIN')
        result=report(db,a.target,a.train_end,a.cal_end,a.validation_end,candles)
    if fingerprint(a.dataset)!=digest:raise ValueError('Source changed')
    result['dataset_sha256']=digest
    write(a.output,result)
    print(json.dumps(result,allow_nan=False))

if __name__=='__main__':main()
