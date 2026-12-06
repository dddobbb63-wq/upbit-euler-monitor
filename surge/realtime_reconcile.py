"""Post-capture aggregate reconciliation, not a proof of individual trade completeness."""
import argparse
import json
import math
import sqlite3
import time
from pathlib import Path

from surge.market import Upbit, Blocked, Candle, Frame, iso
from surge.realtime_trades import MINUTE, MAX_LAG, metrics
from surge.realtime_accumulation import accumulation_windows

FRAME = Frame('candles/minutes/1', 200, 60)
MAX_MARKETS = 24
MAX_EXPANDED_MARKETS = 48
EXPANDED_START_BUDGET_MS = 60_000
MAX_MINUTES = 105


def rest_bars(client, market, start, end):
    if not (start % MINUTE == end % MINUTE == 0 and
            0 < end-start <= MAX_MINUTES*MINUTE):
        raise ValueError('Invalid minute range')
    rows = client.get(FRAME.path, market=market, to=iso(end//1000), count=200)
    if not isinstance(rows, list) or len(rows)>200:
        raise ValueError('Invalid REST page')
    bars = [Candle.read(r, FRAME, market) for r in rows]
    ts = [b.t*1000 for b in bars]
    if any(t>=end for t in ts) or any(a<=b for a,b in zip(ts,ts[1:])):
        raise ValueError('Invalid REST ordering or boundary')
    # A returned candle at/before start establishes that the page spans
    # the requested range. Without this, an absent minute is unknown.
    spans = bool(ts and ts[-1]<=start)
    return {b.t*1000:b for b in bars if start<=b.t*1000<end},spans


def observed_bars(db, market, session, start, end, decision):
    rows = db.execute("""SELECT ts,received,price,volume,side FROM trades
        WHERE market=? AND session=? AND ts>=? AND ts<? AND received<=?
        ORDER BY ts,sid""",(market,session,start,end,decision))
    buckets={}
    for ts,received,p,v,side in rows:
        t=ts//MINUTE*MINUTE
        q=p*v
        r=buckets.setdefault(t,dict(low=p,high=p,volume=0.,value=0.,
            buy_value=0.,count=0,buy_count=0,max_lag=0))
        r['low']=min(r['low'],p);r['high']=max(r['high'],p)
        r['volume']+=v;r['value']+=q;r['count']+=1
        r['max_lag']=max(r['max_lag'],received-ts)
        if side=='BID':
            r['buy_value']+=q;r['buy_count']+=1
    return buckets


def compare_minutes(observed, bars, spans, start, end):
    states={}; usable={}
    for t in range(start,end,MINUTE):
        a=observed.get(t); b=bars.get(t)
        if b is None:
            # A no-trade interval is not a synthetic price or a buy signal.
            status='unexpected_ws_trade' if a else 'rest_no_trade' if spans else 'unknown_rest_coverage'
        elif a is None:
            status='missing_ws_trades'
        elif a['max_lag']>MAX_LAG:
            status='delayed_ws_trade'
        else:
            same=(math.isclose(a['volume'],b.volume,rel_tol=1e-8,abs_tol=1e-10)
                  and math.isclose(a['value'],b.value,rel_tol=1e-6,abs_tol=.01)
                  and math.isclose(a['low'],b.low,rel_tol=1e-10)
                  and math.isclose(a['high'],b.high,rel_tol=1e-10))
            status='aggregate_match' if same else 'aggregate_mismatch'
            if same:
                usable[t]=(a['value'],a['buy_value'],a['count'],a['buy_count'],a['max_lag'])
        states[t]=status
    return states,usable


def choose(rows,limit):
    def priority(row):
        vals=[x.get('growth_acceleration') for x in row['windows'].values()
              if x.get('status')=='observed_unreconciled' and x.get('meets_research_value_floor')]
        return max((v for v in vals if type(v) in (float,int) and math.isfinite(v)),default=-math.inf)
    return sorted(rows,key=lambda r:(-priority(r),r['market']))[:limit]


def reconcile(client, db, report, limit=MAX_MARKETS, *, selection=None, deadline_ms=None,
              clock_ms=lambda:time.time_ns()//1000000):
    if type(limit) is not int or not 1<=limit<=MAX_EXPANDED_MARKETS or report.get('mode')!='research_only':
        raise ValueError('Invalid research report or budget')
    end=report['closed_end_ms'];decision=report['decision_at_ms']
    first=report['first_received_ms'];last=report['last_received_ms']
    if not all(type(x) is int for x in (end,decision,first,last)) or not first<=last<=decision or end>min(last,decision-MAX_LAG):
        raise ValueError('Invalid capture chronology')
    if limit>MAX_MARKETS and (selection is None or deadline_ms is None):
        raise ValueError('Expanded verification requires explicit selection and deadline')
    if deadline_ms is not None and (type(deadline_ms) is not int or not decision<deadline_ms<=decision+EXPANDED_START_BUDGET_MS):
        raise ValueError('Invalid verification deadline')
    start=max((first+MINUTE-1)//MINUTE*MINUTE,end-MAX_MINUTES*MINUTE)
    rows=report['rows']
    if len({r['market'] for r in rows})!=len(rows):
        raise ValueError('Duplicate market')
    if selection is None:selected=choose(rows,limit)
    else:
        by_market={r['market']:r for r in rows}
        if len(selection)>limit or len(set(selection))!=len(selection) or not set(selection)<=set(by_market):
            raise ValueError('Invalid explicit reconciliation selection')
        selected=[by_market[m] for m in selection]
    output=[];stop_reason=None
    for row in selected:
        if deadline_ms is not None and clock_ms()>=deadline_ms:
            stop_reason='start_deadline';break
        m=row['market']
        if start>=end:
            output.append({'market':m,'status':'no_closed_minutes'});continue
        try:
            bars,spans=rest_bars(client,m,start,end)
            observed=observed_bars(db,m,report['session'],start,end,decision)
            states,usable=compare_minutes(observed,bars,spans,start,end)
        except Blocked:
            output.append({'market':m,'status':'api_blocked'})
            stop_reason='api_blocked';break
        except (ValueError,RuntimeError,OSError,KeyError) as exc:
            output.append({'market':m,'status':'rest_error','reason':str(exc)})
            continue
        from collections import Counter
        windows={str(w):metrics(usable,end,w) for w in (1,3,5)}
        for w in windows.values():
            if w['status']=='observed_unreconciled':
                w['status']='aggregate_matched_research'
        output.append({'market':m,'status':'checked','page_spans_start':spans,
                       'counts':dict(Counter(states.values())),
                       'minute_states':{str(t):s for t,s in states.items()},
                       'windows':windows,
                       'accumulation_research':accumulation_windows(states,usable,end)})
    done={r['market'] for r in output}
    return {'mode':'post_capture_research_only','source_decision_at_ms':decision,
            'reconciled_at_ms':clock_ms(),'closed_end_ms':end,
            'verification_stop_reason':stop_reason,'verification_start_deadline_ms':deadline_ms,
            'rows':output,'unchecked_markets':sorted(r['market'] for r in rows if r['market'] not in done),
            'limitations':['Post-capture REST checks are not available at the original decision.',
                           'OHLCV aggregate agreement is not proof of all trades or side completeness.',
                           'Original acceleration windows exclude no-trade minutes; separate accumulation research allows REST-covered inactivity as zero turnover only.',
                           'Accumulation flags are uncalibrated and retrospective; no wallet ownership or actual order execution inferred.',
                           'No live eligibility or probability changes.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--db',type=Path,default=Path('realtime-output/tape.sqlite3'))
    p.add_argument('--report',type=Path,default=Path('realtime-output/report.json'))
    p.add_argument('--output',type=Path,default=Path('realtime-output/reconciled.json'))
    p.add_argument('--limit',type=int,default=MAX_MARKETS)
    args=p.parse_args()
    source=json.loads(args.report.read_text(encoding='utf-8'))
    db=sqlite3.connect(args.db.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        result=reconcile(Upbit(),db,source,args.limit)
    finally:
        db.close()
    temp=args.output.with_suffix('.tmp')
    temp.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    temp.replace(args.output)


if __name__=='__main__':
    main()
