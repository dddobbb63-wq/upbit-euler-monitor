"""Research-only pressure persistence and sell-pressure diagnostics.

Uses recorded public book snapshots and trades; no participant identity or intent.
"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

from surge.orderbook_research import depth_metrics
from surge.realtime_trades import MAX_LAG, MAX_FUTURE

WINDOW=30000
MAX_GAP=5000
MIN_BOOKS=8
MIN_TRADES=10
MIN_VALUE=1_000_000


def finite(x):
    return type(x) in (int,float) and math.isfinite(x)


def assess(market,books,trades,end):
    """Assess two non-overlapping 30s windows using only received-by-end events."""
    start=end-2*WINDOW
    def unknown(reason):
        return {'market':market,'status':'insufficient','reason':reason}
    selected=[b for b in books if b['market']==market and start<=b['received']<=end]
    if any(not -MAX_FUTURE<=b['received']-b['ts']<=MAX_LAG for b in selected):
        return unknown('stale_book')
    if any(b['ts']<=a['ts'] or b['received']<a['received'] for a,b in zip(selected,selected[1:])):
        return unknown('nonmonotonic_book')
    ticks={}
    for t in trades:
        m,sid,ts,received,p,v,side=t
        if m!=market or not start<=received<=end:
            continue
        if not -MAX_FUTURE<=received-ts<=MAX_LAG:
            return unknown('stale_trade')
        if sid in ticks:
            if ticks[sid][2:3]+ticks[sid][4:]!=t[2:3]+t[4:]:
                return unknown('conflicting_trade')
            continue
        ticks[sid]=t
    def block(left,right):
        b=[x for x in selected if left<=x['received']<right]
        if len(b)<MIN_BOOKS or any(y-x>MAX_GAP for x,y in zip(
                [left]+[x['received'] for x in b],[x['received'] for x in b]+[right])):
            return None
        # Time-weighted book state; rapid update bursts don't get extra votes.
        durations=[b[i+1]['received']-x['received'] if i+1<len(b) else right-x['received']
                   for i,x in enumerate(b)]
        d=[depth_metrics(x) for x in b]
        if any(not finite(x['imbalance']) or not finite(x['spread_bps']) for x in d):
            return None
        observed=sum(durations)
        if observed<=0:return None
        positive=sum(w for w,x in zip(durations,d) if x['imbalance']>=.15)/observed
        wide=sum(w for w,x in zip(durations,d) if x['spread_bps']>100)/observed
        t=[x for x in ticks.values() if left<=x[2]<right and x[3]<right]
        q=sum(x[4]*x[5] for x in t)
        buy=sum(x[4]*x[5] for x in t if x[6]=='BID')
        if len(t)<MIN_TRADES or q<MIN_VALUE:return None
        first=min(t,key=lambda x:(x[2],x[1]))[4]
        last=max(t,key=lambda x:(x[2],x[1]))[4]
        return {'book_samples':len(b),'observed_book_ms':observed,
                'positive_depth_time_share':positive,'wide_spread_time_share':wide,
                'median_imbalance':median(x['imbalance'] for x in d),
                'trade_count':len(t),'value_krw':q,'buy_share':buy/q,
                'cvd_krw':2*buy-q,'trade_return':last/first-1}
    a=block(start,start+WINDOW);b=block(start+WINDOW,end)
    if a is None or b is None:return unknown('insufficient_covered_observations')
    flags=[]
    if b['wide_spread_time_share']>=.25:flags.append('wide_spread')
    if b['positive_depth_time_share']>=.6 and b['buy_share']<.45:
        flags.append('book_trade_disagreement')
    if a['positive_depth_time_share']>=.6 and b['positive_depth_time_share']<.25:
        flags.append('positive_depth_not_persistent')
    if b['buy_share']<.45 and b['trade_return']<=-.003 and b['value_krw']>=a['value_krw']:
        flags.append('sell_pressure_with_price_decline')
    if b['buy_share']>=.6 and b['trade_return']<=-.003:
        flags.append('buy_pressure_without_price_support')
    if flags:status='pressure_risk_watch'
    elif (min(a['positive_depth_time_share'],b['positive_depth_time_share'])>=.6
          and min(a['buy_share'],b['buy_share'])>=.58 and b['trade_return']>=0):
        status='consistent_observed_buy_pressure'
    else:status='unconfirmed'
    return {'market':market,'status':status,'flags':flags,'previous':a,'current':b}


def run(events,end):
    books=[];trades=[];markets=set()
    for record in events:
        if record['type']=='book':
            b=record['book'];books.append(b);markets.add(b['market'])
        elif record['type']=='trade':
            t=tuple(record['trade']);trades.append(t);markets.add(t[0])
        else:raise ValueError('Unexpected event type')
    rows=[assess(m,books,trades,end) for m in sorted(markets)]
    return {'mode':'pressure_risk_research_only','decision_at_ms':end,
            'counts':dict(Counter(r['status'] for r in rows)),'rows':rows,
            'limitations':['Received-time book sampling, exchange-time trades; no future arrivals.',
                           'Snapshot gaps and side totals are not independently reconciled.',
                           'Risk flags do not identify spoofing, cancellations, or distribution.',
                           'Heuristic thresholds unvalidated; no trading eligibility changes.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--events',type=Path,required=True)
    p.add_argument('--book-report',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    source=json.loads(a.book_report.read_text())
    if source.get('mode')!='orderbook_research_only':raise ValueError('Wrong report mode')
    end=source['decision_at_ms']
    if type(end) is not int or end<=0:raise ValueError('Invalid decision')
    with a.events.open() as stream:
        result=run((json.loads(line) for line in stream),end)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    tmp.replace(a.output)


if __name__=='__main__':
    main()
