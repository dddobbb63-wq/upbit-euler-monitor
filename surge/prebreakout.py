"""Closed candle pre-breakout hypotheses, distinct from continuation.
Candle turnover is not signed order flow. No claim of accumulation.
"""
from statistics import mean,median
from surge.market import Candle
from surge.continuation_research import finite

STEP=300
LOOKBACK=24
MODELS=('compression','turnover_acceleration','combined')

def features(bars,end):
    if len(bars)!=LOOKBACK or [b.t for b in bars]!=list(range(end-LOOKBACK*STEP,end,STEP)):
        return None
    if any(not all(finite(x) and x>0 for x in (b.open,b.high,b.low,b.close,b.volume))
           or not finite(b.value) or b.value<0 or b.low>min(b.open,b.close)
           or b.high<max(b.open,b.close) for b in bars):
        return None
    base=bars[:-3];recent=bars[-3:];previous=bars[-6:-3]
    ref=median(b.value for b in base)
    turnover=mean(b.value for b in recent)
    prev=mean(b.value for b in previous)
    if ref<=0 or prev<=0:return None
    low=min(b.low for b in base);high=max(b.high for b in base)
    last=recent[-1].close
    return {'base_range':high/low-1,'base_return':base[-1].close/base[0].open-1,
            'recent_return':last/recent[0].open-1,'hour_return':last/bars[-12].open-1,
            'relative_turnover':turnover/ref,'acceleration':turnover/prev,
            'turnover':turnover,'close_vs_base_high':last/high-1,
            'up_closes':sum(b.close>b.open for b in recent),
            'close_location':(last-recent[-1].low)/(recent[-1].high-recent[-1].low)
                if recent[-1].high>recent[-1].low else 0.5}

def flags(f):
    if f is None:return {k:False for k in MODELS}
    # Fixed hypotheses chosen before this replay. No threshold search.
    common=(f['turnover']>=1e6 and 0<=f['recent_return']<=.025
            and -.03<=f['hour_return']<=.035 and -.025<=f['close_vs_base_high']<=.015
            and f['up_closes']>=2 and f['close_location']>=.6)
    compression=(f['base_range']<=.045 and abs(f['base_return'])<=.025
                 and f['relative_turnover']>=1.5)
    acceleration=(f['relative_turnover']>=2.0 and f['acceleration']>=1.5)
    return {'compression':common and compression,'turnover_acceleration':common and acceleration,
            'combined':common and compression and acceleration}
