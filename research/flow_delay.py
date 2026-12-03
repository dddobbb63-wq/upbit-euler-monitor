"""Fixed-exit entry delay replay using public 1-minute opens; not a fill model."""
from collections import Counter
from math import isfinite
from statistics import mean

from surge.cross_venue import get,iso,STEP
from surge.evaluation_core import next_open,net_return
from surge.market import utc

DELAYS=(1,3,5)
CHASE=.02
HOUR=3600
MAX_MINUTE_CALLS=120


def number(p):
    return type(p) in (int,float) and isfinite(p) and p>0


def minute_opens(venue,market,pub,*,getter=get):
    if venue!='upbit':
        raise ValueError('Unexpected venue')
    a=next_open(pub,60)
    b=next_open(pub+max(DELAYS)*60,60)+60
    rows=getter('upbit','/candles/minutes/1',market=market,count=12,to=iso(b))
    if not isinstance(rows,list):
        raise ValueError('Invalid minute response')
    out={}
    for r in rows:
        if r['market']!=market:
            raise ValueError('Unexpected minute market')
        t=int(utc(r['candle_date_time_utc']).timestamp())
        price=r['opening_price']
        if t%60 or not number(price) or not number(r['candle_acc_trade_volume']):
            raise ValueError('Invalid or untraded minute')
        if not a<=t<b:
            continue
        if t in out:
            raise ValueError('Duplicate minute candle')
        out[t]=price
    return out


def replay_delay(opens,bars,pub):
    """Compare strictly later opens, with a common four-hour five-minute close."""
    reference=opens.get(next_open(pub,60))
    end=int((pub+4*HOUR)//STEP)*STEP
    closing=bars.get(end-STEP)
    exit_close=closing.c if closing is not None else None
    result={}
    for d in DELAYS:
        stamp=next_open(pub+d*60,60)
        px=opens.get(stamp)
        row={'delay_minutes':d,'modeled_entry_at':stamp,'net_return':None,
             'execution_confirmed':False}
        if not number(px) or not number(reference):
            row.update(status='unknown',reason='minute_entry_or_reference_missing')
        elif px/reference-1>=CHASE:
            row.update(status='skipped_chase',price_move_since_release=px/reference-1)
        elif not number(exit_close):
            row.update(status='unknown',reason='common_exit_missing')
        else:
            row.update(status='modeled',entry_price=px,exit_price=exit_close,
                       net_return=net_return(px,exit_close),price_move_since_release=px/reference-1)
        result[str(d)]=row
    return result


def summarize(rows):
    arms={str(d):Counter() for d in DELAYS}
    profits={str(d):[] for d in DELAYS}
    known_policy={str(d):[] for d in DELAYS}
    paired={str(d):[] for d in DELAYS if d!=1}
    for r in rows:
        for k,arm in r.items():
            arms[k][arm['status']]+=1
            if arm['status']=='modeled':
                profits[k].append(arm['net_return'])
                known_policy[k].append(arm['net_return'])
            if arm['status']=='skipped_chase':
                known_policy[k].append(0.)  # policy deliberately holds cash
        if all(x['status']!='unknown' for x in r.values()):
            base=r['1']['net_return'] or 0.
            for k in paired:
                paired[k].append((r[k]['net_return'] or 0.)-base)
    return {'mode':'fixed_exit_candle_proxy_v1','unique_signal_candidates':len(rows),
            'arms':{k:{'counts':c,'mean_cost_adjusted_return_filled_proxy':mean(profits[k]) if profits[k] else None,
                       'mean_policy_return_known_cases':mean(known_policy[k]) if known_policy[k] else None}
                    for k,c in arms.items()},
            'paired_vs_1min':{k:{'count':len(v),'mean_policy_net_return_delta':mean(v) if v else None}
                             for k,v in paired.items()},
            'execution_confirmed':False,'promotion_allowed':False,
            'limitations':['Minute open is a price proxy; displayed depth and attainable sizes are not known historically.',
                            'Each position uses the same final 5-minute close, without assumed target fills.',
                            'Cash is included only for verified chase skips; unknown outcomes are excluded from paired estimates.']}
