"""Fixed selective alert research: choose policies on calibration only, not validation."""
from collections import defaultdict
from itertools import groupby
import math
from statistics import mean

from surge.backtest import K,DAY
from surge.event_dataset import cluster

# Raw model outputs are ranking scores, not validated probabilities.
QUANTILES=(0.,.5,.75,.9,.95,.98)
MIN_ALERTS=50
MIN_HITS=10
MIN_DAYS=7
MIN_KNOWN=.90
MIN_EPISODE_RECALL=.30

def ranked(rows,scores):
    if len(rows)!=len(scores) or any(not math.isfinite(p) for p in scores):
        raise ValueError('Invalid scores')
    if any(a[0]>b[0] for a,b in zip(rows,rows[1:])):
        raise ValueError('Unsorted cohorts')
    for _,g in groupby(zip(rows,scores),key=lambda p:p[0][0]):
        group=list(g)
        if len(group)>=K:
            yield group,sorted(group,key=lambda p:(-p[1],p[0][1]))[:K]

def thresholds(rows,scores):
    v=sorted(p for g,picks in ranked(rows,scores) for r,p in picks)
    if not v:return []
    return sorted(set(v[math.floor(q*(len(v)-1))] for q in QUANTILES))

def evaluate(rows,scores,threshold):
    if not math.isfinite(threshold):raise ValueError('Nonfinite threshold')
    budget=selected=hits=unknown=cohorts=active=0
    all_windows=defaultdict(list);hit_windows=defaultdict(list)
    day_returns=defaultdict(list);alert_days=set()
    returns=[]
    for group,picks in ranked(rows,scores):
        budget+=len(picks);cohorts+=1
        for r,p in group:
            if r[5]==1:all_windows[r[1]].append((r[6],r[7]))
        chosen=[(r,p) for r,p in picks if p>=threshold]
        active+=bool(chosen)
        for r,p in chosen:
            selected+=1
            day=int(r[2]//DAY);alert_days.add(day)
            if r[5] is None:
                unknown+=1
            else:
                returns.append(r[8]);day_returns[day].append(r[8])
                if r[5]:
                    hits+=1;hit_windows[r[1]].append((r[6],r[7]))
    episodes=detected=0
    for m,windows in all_windows.items():
        for start,first,last,n in cluster(windows):
            episodes+=1
            detected+=any(start<=entry<last and hit<=last for entry,hit in hit_windows[m])
    known=selected-unknown
    return {'threshold':threshold,'cohorts':cohorts,'active_cohorts':active,
        'alerts':selected,'available_budget':budget,'alert_days':len(alert_days),
        'hits':hits,'unknown':unknown,'known_fraction':known/selected if selected else None,
        'precision_bounds':[hits/selected,(hits+unknown)/selected] if selected else None,
        'positive_episodes':episodes,'detected_episodes':detected,
        'episode_recall':detected/episodes if episodes else None,
        'mean_known_target_net_return':mean(returns) if returns else None,
        'mean_daily_known_target_net_return':mean(mean(v) for v in day_returns.values()) if day_returns else None,
        'positive_known_return_days':sum(mean(v)>0 for v in day_returns.values()),
        'known_return_days':len(day_returns)}

def supported(m):
    return (m['alerts']>=MIN_ALERTS and m['hits']>=MIN_HITS and
        m['alert_days']>=MIN_DAYS and m['known_fraction'] is not None and
        m['known_fraction']>=MIN_KNOWN and m['episode_recall'] is not None and
        m['episode_recall']>=MIN_EPISODE_RECALL and
        m['mean_known_target_net_return'] is not None and m['mean_known_target_net_return']>0 and
        m['mean_daily_known_target_net_return'] is not None and m['mean_daily_known_target_net_return']>0)

def choose(rows,scores):
    candidates=[evaluate(rows,scores,t) for t in thresholds(rows,scores)]
    valid=[m for m in candidates if supported(m)]
    # No fallback: if no candidate meets the predetermined gates, abstain.
    selected=max(valid,key=lambda m:(m['mean_daily_known_target_net_return'],m['precision_bounds'][0],m['alerts'],-m['threshold'])) if valid else None
    return {'selected':selected,'candidates':candidates}

def compare(cal,validation,cal_scores,val_scores):
    names=('lightgbm','xgboost','ensemble')
    policies={}
    for name in names:
        decision=choose(cal,cal_scores[name])
        selection=decision['selected']
        policies[name]={'status':'no_calibration_policy' if selection is None else 'descriptive_validation_only',
            'calibration':decision,
            'validation':evaluate(validation,val_scores[name],selection['threshold']) if selection is not None else None}
    return {'mode':'selective_research_only','policies':policies,
        'gates':{'min_alerts':MIN_ALERTS,'min_hits':MIN_HITS,'min_days':MIN_DAYS,
                 'min_known_fraction':MIN_KNOWN,'min_episode_recall':MIN_EPISODE_RECALL,
                 'require_positive_mean_return':True,'require_positive_mean_daily_return':True},
        'limitations':['Threshold grid and selection use calibration only; no reserved outcomes read.',
            'Validation period was previously examined; exploratory, not independent.',
            'Raw score threshold is not a probability. No candidate is a valid result.',
            'Unknowns remain in precision denominator; net returns use known labels only.',
            'Overlapping trades and liquidity effects not simulated; target returns are not portfolio returns.',
            'No live alerts or scoring changed.']}
