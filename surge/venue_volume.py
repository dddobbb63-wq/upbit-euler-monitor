"""Unsigned overseas volume anomaly and paired domestic compression audit.

Every external condition is evaluated at the original domestic decision.
Never select trades after reading outcomes; missing evidence is a third state.
"""
from collections import Counter,defaultdict
from math import isfinite
from statistics import mean,median
from surge.market import Candle
from surge.cross_venue import STEP,BASE
from surge.prebreakout import features,flags
from surge.evaluation_core import evaluate_path,next_open
from surge.second_leg_replay import HORIZON,DELAY,TARGET,stats

LOOKBACK=24
VENUES=tuple(v for v in BASE if v!='upbit')
FILTERS=VENUES+('overseas_any','overseas_both')
# Predeclared, uncalibrated initial thresholds; not learned from outcomes.
MIN_RVOL=2.
MIN_ACCEL=1.5

def anomaly(bars,t):
    seq=[bars.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
    if any(b is None for b in seq):return None
    if any(b.t!=k or not isfinite(b.v) or b.v<=0
           for k,b in zip(range(t-LOOKBACK*STEP,t,STEP),seq)):return None
    ref=median(b.v for b in seq[:-3])
    previous=mean(b.v for b in seq[-6:-3])
    recent=mean(b.v for b in seq[-3:])
    if ref<=0 or previous<=0:return None
    ret=seq[-1].c/seq[-3].o-1
    if not isfinite(ret):return None
    rvol=recent/ref;accel=recent/previous
    return {'relative_base_volume':rvol,'acceleration':accel,'return_15m':ret,
            'volume_anomaly':rvol>=MIN_RVOL and accel>=MIN_ACCEL,
            'positive_confirmation':rvol>=MIN_RVOL and accel>=MIN_ACCEL and 0<ret<=.03}

def filter_states(observations):
    result={v:(None if observations.get(v) is None else observations[v]['positive_confirmation'])
            for v in VENUES}
    a,b=result['binance'],result['coinbase']
    # Keep fixed common support: neither missing venue is interpreted as false.
    result['overseas_any']=None if a is None or b is None else a or b
    result['overseas_both']=None if a is None or b is None else a and b
    return result

def domestic_bars(bars):
    return {t:Candle(t,b.o,b.h,b.l,b.c,b.v,b.q) for t,b in bars.items() if b.q is not None}

def outcome(bars,t,horizon,target):
    pub=t+DELAY
    x=evaluate_path(bars,pub,next_open(pub,STEP),pub+horizon,STEP,target,
                    missing_policy='full_horizon')
    return None if x is None else {'positive':x.hit,'net_return':x.net_return,
                                   'adverse_excursion':x.mae}

def summarize(rows):
    result={}
    for k in FILTERS:
        matched=[r for r in rows if r['states'][k] is not None]
        retained=[r for r in matched if r['states'][k]]
        rejected=[r for r in matched if not r['states'][k]]
        missing=[r for r in rows if r['states'][k] is None]
        a=stats([r['label'] for r in matched]);b=stats([r['label'] for r in retained])
        c=stats([r['label'] for r in rejected]);d=stats([r['label'] for r in missing])
        result[k]={'common_support':a,'retained':b,'rejected':c,'external_unknown':d,
                   'retained_fraction':len(retained)/len(matched) if matched else None,
                   'known_hits_retained_fraction':b['positive']/a['positive'] if a['positive'] else None,
                   'known_misses_removed_fraction':c['negative']/a['negative'] if a['negative'] else None,
                   'precision_delta_known':b['known_event_rate']-a['known_event_rate']
                       if b['known_event_rate'] is not None and a['known_event_rate'] is not None else None}
    return {'baseline_all':stats([r['label'] for r in rows]),'filters':result}

def evaluate(data,start,end):
    report={}
    for name,a,b in [('first_five_days',start,start+5*86400),('last_two_days',start+5*86400,end)]:
        primary=[];secondary=[];coverage=Counter();market_counts=Counter()
        volume_counts={v:Counter() for v in VENUES}
        for asset,venues in data.items():
            bars=domestic_bars(venues.get('upbit',{}));next_allowed=a
            for t in range(a+LOOKBACK*STEP,b-HORIZON-DELAY+1,STEP):
                coverage['decision_slots']+=1
                external={v:anomaly(venues.get(v,{}),t) for v in VENUES}
                for v,x in external.items():
                    volume_counts[v]['grid']+=1
                    if x is None:
                        volume_counts[v]['unknown']+=1
                    else:
                        volume_counts[v]['observed']+=1
                        volume_counts[v]['volume_anomaly']+=int(x['volume_anomaly'])
                        volume_counts[v]['positive_confirmation']+=int(x['positive_confirmation'])
                seq=[bars.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
                f=features(seq,t) if all(x is not None for x in seq) else None
                if f is not None:coverage['domestic_ready']+=1
                if not flags(f)['compression']:continue
                coverage['raw_compression']+=1
                if t<next_allowed:continue
                # All filters inherit the same original baseline selection and cooldown.
                next_allowed=t+DELAY+HORIZON
                market_counts[asset]+=1
                states=filter_states(external)
                primary.append({'states':states,'label':outcome(bars,t,HORIZON,TARGET)})
                secondary.append({'states':states,'label':outcome(bars,t,3600,.01)})
        report[name]={'coverage':dict(coverage),'baseline_signals_by_market':dict(market_counts),
                      'external_activity':{v:dict(c) for v,c in volume_counts.items()},
                      'primary_4h_5pct':summarize(primary),'diagnostic_1h_1pct':summarize(secondary)}
    return {'mode':'paired_external_volume_research_only','splits':report,
            'promotion_allowed':False,
            'limitations':['Unsigned base volume, not buy pressure or order flow.',
                           'Raw observed 5m paths, not independently reconciled h1 aggregates.',
                           'Fixed domestic signals and cooldown; rejected signals do not release cooldown.',
                           'Unknown external evidence is separate; two-venue rules require both feeds.',
                           'One-week exploratory sample of eight liquid assets, not an altcoin market-wide test.',
                           'No historical receipt timestamps, trading eligibility, FX correction or actual fills.',
                           'Primary 4h/5pct target unchanged; 1h/1pct auxiliary diagnostic is not a replacement.']}
