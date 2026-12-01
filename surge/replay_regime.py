"""Point-in-time candle-only regime diagnostics, never live policy selection."""
from collections import Counter,defaultdict
from itertools import groupby
import json
import math
from statistics import median
from surge.backtest import DAY,HOUR,K
from surge.replay_ml import metrics,random_metrics

REGIMES=('risk_on','risk_off','quiet','mixed','unknown')
MIN_MARKETS=8
MIN_COVERAGE=.70
MIN_COHORTS=100
MIN_DAYS=10
MIN_EPISODES=20

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def classify(btc4,breadth,n,total):
    if (not finite(btc4) or not finite(breadth) or not 0<=breadth<=1
            or n<MIN_MARKETS or not total or n/total<MIN_COVERAGE):
        return 'unknown'
    if btc4>=.01 and breadth>=.6:return 'risk_on'
    if btc4<=-.01 and breadth<=.4:return 'risk_off'
    if abs(btc4)<.005 and .4<=breadth<=.6:return 'quiet'
    return 'mixed'

def context(db,candles,start,end):
    # Only closed candles before each decision; even the context reader is
    # bounded by the development/validation interval, not the reserved period.
    if start%HOUR or end%HOUR or end<=start:raise ValueError('Invalid range')
    closes=dict(candles.execute("SELECT t,c FROM candles WHERE market='KRW-BTC' AND frame='h1' AND t>=? AND t<?",
                              (start-25*HOUR,end)))
    ranges=candles.execute("SELECT start,end FROM coverage WHERE market='KRW-BTC' AND frame='h1' AND end>? AND start<?",
                          (start-25*HOUR,end)).fetchall()
    def returns(t):
        times=list(range(t-25*HOUR,t,HOUR))
        if not all(finite(closes.get(i)) and closes[i]>0 for i in times) or not any(a<=times[0] and t<=z for a,z in ranges):
            return None,None
        return closes[t-HOUR]/closes[t-5*HOUR]-1,closes[t-HOUR]/closes[t-25*HOUR]-1
    cohort=json.loads(db.execute("SELECT value FROM metadata WHERE key='markets'").fetchone()[0])
    if len(set(cohort))!=len(cohort) or len(cohort)<1:raise ValueError('Invalid fixed cohort')
    result={}
    for t,g in groupby(db.execute("SELECT as_of,market,features FROM replay_samples WHERE as_of>=? AND as_of<? ORDER BY as_of,market",(start,end)),key=lambda r:r[0]):
        rows=list(g)
        if len(rows)!=len(cohort) or {r[1] for r in rows}!=set(cohort):raise ValueError('Incomplete fixed cohort')
        features=[json.loads(r[2]) for r in rows]
        changes=[f.get('h1.return_1') for f in features if finite(f.get('h1.return_1'))]
        rvol=[f['h1.rvol20'] for f in features if finite(f.get('h1.rvol20'))]
        atr=[f['h1.atr_pct'] for f in features if finite(f.get('h1.atr_pct'))]
        breadth=sum(x>0 for x in changes)/len(changes) if changes else None
        b4,b24=returns(t)
        result[t]={'regime':classify(b4,breadth,len(changes),len(cohort)),
                   'btc_4h_return':b4,'btc_24h_return':b24,'sample_breadth':breadth,
                   'breadth_coverage':len(changes)/len(cohort),
                   'median_relative_volume':median(rvol) if rvol else None,
                   'median_atr_pct':median(atr) if atr else None}
    return result

def compare(rows,scores,contexts):
    if any(len(v)!=len(rows) for v in scores.values()):raise ValueError('Prediction length mismatch')
    grouped=defaultdict(list)
    for i,r in enumerate(rows):
        reg=contexts.get(r[0],{}).get('regime','unknown')
        if reg not in REGIMES:raise ValueError('Invalid regime')
        grouped[reg].append(i)
    output={}
    for reg in REGIMES:
        idx=grouped[reg];part=[rows[i] for i in idx]
        report={'baseline':metrics(part,[r[3] for r in part]),'random':random_metrics(part)}
        for name in ('lightgbm','xgboost','ensemble'):
            report[name]=metrics(part,[scores[name][i] for i in idx])
        base=report['baseline']
        sufficient=reg!='unknown' and base['cohorts']>=MIN_COHORTS and base['days']>=MIN_DAYS and base['positive_episode_count']>=MIN_EPISODES
        output[reg]={'status':'descriptive_only' if sufficient else 'insufficient_support','metrics':report}
    return {'mode':'fixed_cohort_regime_diagnostics','regimes':output,
            'thresholds':{'min_markets':MIN_MARKETS,'min_breadth_coverage':MIN_COVERAGE,
                          'min_cohorts':MIN_COHORTS,'min_days':MIN_DAYS,'min_episodes':MIN_EPISODES},
            'limitations':['Breadth is fixed 12-symbol cohort breadth, not entire market.',
                'BTC returns from closed covered hourly candles; missing context remains unknown.',
                'Volume and ATR are diagnostics, not policy inputs.',
                'Previously inspected validation window, not independent; no regime-specific policy selected.',
                'No live scoring or probability changes.']}
