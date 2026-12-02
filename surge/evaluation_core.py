"""Shared closed-candle outcome semantics; policies are explicit and versioned."""
from dataclasses import dataclass
from math import floor,isfinite

FEE=.0005
SLIPPAGE=.001
POLICIES={'until_exit','full_horizon'}
VERSION='1.0'


def net_return(entry,exit):
    return exit*(1-SLIPPAGE)*(1-FEE)/(entry*(1+SLIPPAGE)*(1+FEE))-1


def next_open(publication,step):
    return (floor(publication/step)+1)*step


@dataclass(frozen=True,slots=True)
class Evaluation:
    entry:int
    exit:int
    entry_price:float
    net_return:float
    hit:bool
    mae:float | None
    mfe:float


def evaluate_path(bars,publication,entry,end,step,target,*,missing_policy):
    """Price-only target, costs on both sides, closed bars and strict next entry.

    until_exit: unknown only for a missing bar before exit.
    full_horizon: legacy conservative policy, even after a confirmed hit.
    MAE/MFE include the entire exit candle; intrabar sequence is unknown.
    Caller supplies independently quality-verified observed candles.
    """
    if missing_policy not in POLICIES:raise ValueError('Unknown missing policy')
    if (type(step) is not int or step<=0 or type(entry) is not int or type(end) is not int
        or entry%step or end%step or not isfinite(publication)):
        raise ValueError('Invalid evaluation chronology')
    if target is not None and (not isfinite(target) or target<=0):
        raise ValueError('Invalid target')
    if entry<next_open(publication,step) or entry>=end:return None
    if missing_policy=='full_horizon' and any(bars.get(t) is None for t in range(entry,end,step)):
        return None
    first=bars.get(entry)
    if first is None:return None
    price=first.open
    if not isfinite(price) or price<=0:raise ValueError('Invalid entry price')
    low=high=price
    low_complete=True
    for t in range(entry,end,step):
        bar=bars.get(t)
        if bar is None:return None
        # Legacy mocks need only high/close; real Candle objects always have low.
        l=getattr(bar,'low',None)
        if l is not None:
            if not isfinite(l) or l<=0:raise ValueError('Invalid low')
            low=min(low,l)
        else:low_complete=False
        h=bar.high;c=bar.close
        if not all(isfinite(x) and x>0 for x in (h,c)):raise ValueError('Invalid candle price')
        high=max(high,h)
        if target is not None and h>=price*(1+target):
            return Evaluation(entry,t+step,price,net_return(price,price*(1+target)),True,low/price-1 if low_complete else None,high/price-1)
    result=net_return(price,c)
    return Evaluation(entry,end,price,result,target is None and result>0,low/price-1 if low_complete else None,high/price-1)
