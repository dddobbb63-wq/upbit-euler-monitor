"""Reviewed Binance spot taker-side quote volume, not wallet ownership."""
from math import isfinite
from statistics import median
from surge.cross_venue import STEP,normalize,get,ASSETS

def signed_metrics(raw,asset,cutoff):
    if asset not in ASSETS or type(cutoff) is not int or cutoff%STEP:raise ValueError('Unmapped or unaligned')
    start=cutoff-24*STEP
    if not isinstance(raw,list) or len(raw)!=24: return None
    bars=normalize('binance',raw,start,cutoff,asset+'USDT')
    values={}
    for x in raw:
        t=x[0]//1000
        if t not in bars or t in values:raise ValueError('Invalid signed candle range')
        q,b=float(x[7]),float(x[10])
        if not isfinite(q) or not isfinite(b) or not 0<=b<=q or q<=0:raise ValueError('Invalid taker volume')
        values[t]=(q,b)
    if set(values)!=set(range(start,cutoff,STEP)):return None
    seq=[values[t] for t in sorted(values)]
    recent=seq[-3:];prior=seq[-6:-3];q=sum(x[0] for x in recent);b=sum(x[1] for x in recent)
    ref=median(x[0] for x in seq[:-3]);pq=sum(x[0] for x in prior)
    cvd=2*b-q;prior_cvd=sum(2*y-x for x,y in prior)
    ret=bars[cutoff-STEP].c/bars[cutoff-3*STEP].o-1
    return {'quote':'USDT','buy_share':b/q,'cvd_quote':cvd,'prior_cvd_quote':prior_cvd,
            'relative_turnover':q/3/ref,'turnover_ratio':q/pq,'return_15m':ret,
            'research_flag':b/q>=.60 and cvd>0 and cvd>prior_cvd and q/3/ref>=2 and q/pq>=1.5 and 0<ret<=.03}
def fetch_raw(asset,cutoff):
    if asset not in ASSETS:raise ValueError('Unmapped asset')
    return get('binance','/klines',symbol=asset+'USDT',interval='5m',
               startTime=(cutoff-24*STEP)*1000,endTime=cutoff*1000-1,limit=24)
