"""Retrospective dual gate: surge ranking and separate conditional return regression."""
import math
from statistics import mean
from surge.replay_ml import vector
from surge.selective_alerts import ranked,thresholds,evaluate,supported

# Fixed policy grid, not optimized on validation.
RETURN_FLOORS=(0.,.001,.0025,.005)
MAX_CAL_ALERT_FRACTION=.65

def fit_return(train,other,spec):
    import numpy as np
    import lightgbm as lgb
    known=[r for r in train if r[5] is not None]
    if len(known)<200 or not spec:
        raise ValueError('Insufficient return training data')
    x=np.array([vector(r,spec) for r in known],dtype=np.float32)
    y=np.array([r[8] for r in known],dtype=np.float64)
    if not np.isfinite(y).all():
        raise ValueError('Invalid return labels')
    # Target is the actual backtest take-profit-or-horizon net return, not the
    # closing-price return, executable market P&L, or an uplift estimate.
    model=lgb.train({'objective':'regression','learning_rate':.05,'num_leaves':15,
                     'max_depth':4,'min_data_in_leaf':50,'lambda_l2':2.,
                     'verbosity':-1,'num_threads':1,'seed':42027,
                     'deterministic':True,'force_col_wise':True},
                    lgb.Dataset(x,label=y),num_boost_round=100)
    z=np.array([vector(r,spec) for r in other],dtype=np.float32)
    return model.predict(z).tolist()

def dual_metrics(rows,surge,returns,score_floor,return_floor):
    if len(rows)!=len(surge) or len(rows)!=len(returns) or not all(
        math.isfinite(v) for v in [*surge,*returns,score_floor,return_floor]):
        raise ValueError('Invalid dual predictions')
    # Preserve surge ranking and top-K budget; only suppress existing picks.
    # -1 is strictly below the minimum permitted raw probability score.
    if any(not 0<=p<=1 for p in surge) or not 0<=score_floor<=1 or return_floor<0:
        raise ValueError('Invalid gate')
    gated=[p if v>=return_floor else -1. for p,v in zip(surge,returns)]
    # Moving an ineligible candidate below the rank cutoff would allow an
    # unintended lower-ranked substitute. Freeze original top K first.
    allowed={(r[0],r[1]) for _,picks in ranked(rows,surge) for r,p in picks}
    gated=[p if (r[0],r[1]) in allowed else -1. for r,p in zip(rows,gated)]
    return evaluate(rows,gated,score_floor)

def choose(cal,surge,returns):
    candidates=[]
    for s in thresholds(cal,surge):
        for f in RETURN_FLOORS:
            m=dual_metrics(cal,surge,returns,s,f)
            m['score_floor']=s;m['return_floor']=f
            candidates.append(m)
    valid=[m for m in candidates if supported(m) and m['available_budget'] and
           m['alerts']/m['available_budget']<=MAX_CAL_ALERT_FRACTION]
    selected=max(valid,key=lambda m:(m['mean_daily_known_target_net_return'],
                 m['precision_bounds'][0],m['alerts'],-m['return_floor'],-m['score_floor'])) if valid else None
    return {'selected':selected,'candidates':candidates}

def compare(train,cal,val,spec,cal_scores,val_scores):
    returns=fit_return(train,cal+val,spec)
    rc,rv=returns[:len(cal)],returns[len(cal):]
    result={}
    for name in ('lightgbm','xgboost','ensemble'):
        p=choose(cal,cal_scores[name],rc)
        chosen=p['selected']
        v=dual_metrics(val,val_scores[name],rv,chosen['score_floor'],chosen['return_floor']) if chosen else None
        result[name]={'calibration':p,'validation':v,'status':
            'no_calibration_policy' if chosen is None else
            'descriptive_validation_positive' if supported(v) and v['alerts']/max(1,v['available_budget'])<=MAX_CAL_ALERT_FRACTION
            else 'validation_gate_failed'}
    errors=[(p-r[8]) for r,p in zip(val,rv) if r[5] is not None]
    return {'mode':'retrospective_dual_gate_only','policies':result,
        'return_validation_mae':mean(abs(e) for e in errors) if errors else None,
        'return_validation_bias':mean(errors) if errors else None,
        'return_floors':RETURN_FLOORS,'max_calibration_alert_fraction':MAX_CAL_ALERT_FRACTION,
        'limitations':['Return model learns take-profit-or-horizon target net returns on training only.',
                       'Policy chosen on calibration only; validation previously inspected.',
                       'No substitute candidates, no forced alerts, no reserved outcomes read.',
                       'Known target returns are not portfolio P&L; unknown outcomes omitted from return estimates.',
                       'No live scoring change; positive descriptive validation is not a deployment gate.']}
