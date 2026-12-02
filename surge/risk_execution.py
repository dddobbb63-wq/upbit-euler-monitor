"""Research-only stop execution assumptions on closed, observed OHLC bars."""
from math import isfinite
from statistics import mean
from surge.evaluation_core import next_open,net_return

POLICIES=('no_stop','fixed_2pct','fixed_3pct','atr_2x','support_buffer')
STEP=300
HORIZON=14400
TARGET=.05

def stop_plan(history,pattern):
    # All inputs must precede the decision; no entry or future candle used.
    atr=None
    if len(history)>=15:
        tail=history[-15:]
        if all(b.t-a.t==STEP for a,b in zip(tail,tail[1:])):
            atr=mean(max(b.high-b.low,abs(b.high-a.close),abs(b.low-a.close))
                     for a,b in zip(tail,tail[1:]))
    trough=next((b.low for b in history if b.t==pattern.get('trough_t')),None)
    return {'atr_14':atr,'support':trough}

def stop_price(policy,entry,plan):
    if policy=='no_stop':return None
    if policy=='fixed_2pct':return entry*.98
    if policy=='fixed_3pct':return entry*.97
    if policy=='atr_2x':
        a=plan.get('atr_14')
        return entry-2*a if a is not None and isfinite(a) and a>0 else None
    if policy=='support_buffer':
        a=plan.get('support')
        return a*.995 if a is not None and isfinite(a) and a>0 else None
    raise ValueError('Unknown policy')

def simulate(bars,decision,policy,plan,*,require_full=True):
    entry_t=next_open(decision,STEP);end=int((decision+HORIZON)//STEP)*STEP
    path=[bars.get(t) for t in range(entry_t,end,STEP)]
    if not path or path[0] is None:return {'status':'unknown','reason':'entry_missing'}
    if require_full and any(b is None for b in path):return {'status':'unknown','reason':'path_missing'}
    entry=path[0].open
    if not isfinite(entry) or entry<=0:raise ValueError('Invalid entry')
    stop=stop_price(policy,entry,plan)
    if policy!='no_stop' and (stop is None or not 0<stop<entry):
        return {'status':'unavailable','reason':'stop_not_valid_at_entry'}
    goal=entry*(1+TARGET)
    low=high=entry
    for i,b in enumerate(path):
        if b is None:return {'status':'unknown','reason':'path_missing_before_exit'}
        if not all(isfinite(x) and x>0 for x in (b.open,b.high,b.low,b.close)):
            raise ValueError('Invalid candle')
        low=min(low,b.low);high=max(high,b.high)
        both=stop is not None and b.low<=stop and b.high>=goal
        # If opening gap crosses the stop, assume opening fill, not the stop price.
        # If both levels occur intrabar and order is unknown, assume stop first.
        if stop is not None and b.open<=stop:
            reason='gap_stop';exit_price=b.open
        elif b.open>=goal:
            reason='target';exit_price=goal
        elif stop is not None and b.low<=stop:
            reason='ambiguous_stop_first' if both else 'stop';exit_price=stop
        elif b.high>=goal:
            reason='target';exit_price=goal
        elif i==len(path)-1:
            reason='timeout';exit_price=b.close
        else:continue
        return {'status':'resolved','reason':reason,'net_return':net_return(entry,exit_price),
                'entry':entry_t,'exit':entry_t+(i+1)*STEP,'stop':stop,'target_hit':reason=='target',
                'mae':low/entry-1,'mfe':high/entry-1}
    raise AssertionError('Unreachable')
