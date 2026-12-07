"""Bounded public order-book research; never infer cancellations or trade causality."""
import argparse
from collections import Counter
import asyncio
import json
import math
import time
import uuid
from pathlib import Path

from surge.market import Upbit
from surge.realtime_trades import WS_URL, MAX_LAG, MAX_FUTURE, parse_trade

MAX_MARKETS=12
MAX_EVENTS=200000
MAX_PENDING=10000
MAX_PAIR_MS=5000
DEPTH=5


def numeric(x, positive=False):
    return type(x) in (int,float) and math.isfinite(x) and (x>0 if positive else x>=0)


def parse_book(msg, markets, received):
    if not isinstance(msg,dict):
        raise ValueError('Invalid book')
    m=msg.get('code');t=msg.get('timestamp');units=msg.get('orderbook_units')
    if (msg.get('type')!='orderbook' or m not in markets
        or msg.get('stream_type')!='REALTIME' or msg.get('level')!=0
        or type(t) is not int or t<=0 or type(received) is not int
        or t>received+MAX_FUTURE or not isinstance(units,list)
        or not DEPTH<=len(units)<=30):
        raise ValueError('Invalid book envelope')
    asks=[];bids=[]
    for u in units:
        ap,bp,az,bz=(u.get(k) for k in ('ask_price','bid_price','ask_size','bid_size'))
        if not (numeric(ap,True) and numeric(bp,True) and numeric(az) and numeric(bz)
                and math.isfinite(ap*az) and math.isfinite(bp*bz)):
            raise ValueError('Invalid price or depth')
        asks.append((ap,az));bids.append((bp,bz))
    if (asks[0][0]<=bids[0][0] or any(a[0]>=b[0] for a,b in zip(asks,asks[1:]))
        or any(a[0]<=b[0] for a,b in zip(bids,bids[1:]))):
        raise ValueError('Crossed or unordered book')
    return {'market':m,'ts':t,'received':received,'asks':asks,'bids':bids}


def depth_metrics(book):
    a=book['asks'][:DEPTH];b=book['bids'][:DEPTH]
    ask=sum(p*z for p,z in a);bid=sum(p*z for p,z in b)
    mid=(a[0][0]+b[0][0])/2
    az,bz=a[0][1],b[0][1]
    return {'ask_depth_krw':ask,'bid_depth_krw':bid,
            'imbalance':(bid-ask)/(bid+ask) if bid+ask else None,
            'spread_bps':(a[0][0]-b[0][0])/mid*10000,
            'microprice':(a[0][0]*bz+b[0][0]*az)/(az+bz) if az+bz else None}


def pair_metrics(before, after, trades, overflow=False):
    if (before['market']!=after['market'] or overflow
        or not 0<after['ts']-before['ts']<=MAX_PAIR_MS
        or not 0<=after['received']-before['received']<=MAX_PAIR_MS
        or any(not -MAX_FUTURE<=b['received']-b['ts']<=MAX_LAG for b in (before,after))):
        return {'status':'unverified_pair'}
    # Only common displayed price levels; changes in top-of-book membership
    # cannot establish a cancellation, fill or net replenishment.
    prev=dict(before['asks'][:DEPTH]);cur=dict(after['asks'][:DEPTH])
    shared=prev.keys()&cur.keys()
    reductions={p:max(0,prev[p]-cur[p]) for p in shared}
    adds={p:max(0,cur[p]-prev[p]) for p in shared}
    buy={}
    seen=set()
    for m,sid,ts,received,p,v,side in trades:
        if m!=before['market'] or sid in seen:
            continue
        seen.add(sid)
        if (side=='BID' and before['ts']<ts<=after['ts']
            and before['received']<=received<=after['received']
            and -MAX_FUTURE<=received-ts<=MAX_LAG and p in shared):
            buy[p]=buy.get(p,0)+v
    removed=sum(p*z for p,z in reductions.items())
    replenished=sum(p*z for p,z in adds.items())
    concurrent=min(removed,sum(p*min(z,buy.get(p,0)) for p,z in reductions.items()))
    elapsed=(after['ts']-before['ts'])/1000
    return {'status':'observed_unreconciled','common_ask_levels':len(shared),
            'ask_levels_left_visible_depth':len(prev.keys()-cur.keys()),
            'ask_net_reduction_krw':removed,'ask_net_increase_krw':replenished,
            'reduction_per_second_krw':removed/elapsed,
            'increase_per_second_krw':replenished/elapsed,
            'coincident_buy_upper_bound_krw':concurrent,
            'coincident_buy_fraction':concurrent/removed if removed else None,
            'elapsed_seconds':elapsed}


def wall_diagnostic(before,after,trades,pair):
    """Conservative same-price net reduction diagnostic; not order attribution."""
    if pair.get('status')!='observed_unreconciled':
        return {'status':'unknown_pair','research_flag':False}
    prev=dict(before['asks'][:DEPTH]);cur=dict(after['asks'][:DEPTH])
    seen={};buys={};buy_total=sell_total=0.
    for t in trades:
        m,sid,ts,received,p,v,side=t
        if m!=before['market']:continue
        if sid in seen:
            if seen[sid]!=t:return {'status':'conflicting_trade','research_flag':False}
            continue
        seen[sid]=t
        if not before['ts']<ts<=after['ts']:continue
        if not (before['received']<=received<=after['received'] and -MAX_FUTURE<=received-ts<=MAX_LAG):
            return {'status':'ambiguous_trade_timing','research_flag':False}
        if side=='BID':
            buys[p]=buys.get(p,0.)+v;buy_total+=p*v
        else:sell_total+=p*v
    total_depth=sum(p*z for p,z in prev.items())
    share=buy_total/(buy_total+sell_total) if buy_total+sell_total else None
    levels=[]
    for p in sorted(prev.keys()&cur.keys()):
        initial=p*prev[p];removed=p*max(0.,prev[p]-cur[p])
        if initial<1_000_000 or initial<.20*total_depth or removed<.20*initial:continue
        support=min(removed,p*buys.get(p,0.))
        levels.append({'price':p,'initial_krw':initial,'net_reduction_krw':removed,
                       'coincident_buy_upper_bound_krw':support,
                       'unsupported_net_reduction_krw':max(0.,removed-support),
                       'support_fraction':support/removed})
    spread=depth_metrics(after)['spread_bps']
    mid0=(before['asks'][0][0]+before['bids'][0][0])/2
    mid1=(after['asks'][0][0]+after['bids'][0][0])/2
    drift=mid1/mid0-1
    if not levels:
        status='depth_membership_changed' if prev.keys()!=cur.keys() else 'no_material_wall_reduction'
    elif any(l['support_fraction']<.75 for l in levels):status='unexplained_reduction'
    elif pair['ask_net_increase_krw']>=sum(l['net_reduction_krw'] for l in levels):status='replenishment_or_shift'
    elif share is None or share<.60:status='weak_buy_pressure'
    elif spread>100 or not -.005<=drift<=.01:status='spread_or_price_move_risk'
    else:status='coincident_buy_supported'
    return {'status':status,'research_flag':status=='coincident_buy_supported',
            'levels':levels,'buy_share':share,'cvd_krw':buy_total-sell_total,
            'spread_bps':spread,'mid_return':drift,'attribution_confirmed':False}


class Tracker:
    def __init__(self,markets):
        self.markets=set(markets)
        self.previous={};self.pending={m:[] for m in markets};self.overflow=set()
        self.latest={};self.samples={m:0 for m in markets}
        self.last_pair={};self.last_seen={}
        self.wall={};self.wall_streak={};self.rejected={m:0 for m in self.markets};self.reject_reasons={m:Counter() for m in self.markets}

    def invalidate(self,m):
        self.previous.pop(m,None);self.pending[m].clear();self.overflow.discard(m)
        self.latest.pop(m,None);self.last_pair.pop(m,None);self.last_seen.pop(m,None)
        self.wall.pop(m,None);self.wall_streak.pop(m,None)

    def accept_book(self,data,received,*,isolate=False):
        try:b=parse_book(data,self.markets,received)
        except (ValueError,TypeError,AttributeError) as exc:
            m=data.get('code') if isinstance(data,dict) else None
            if not isolate or not isinstance(m,str) or m not in self.markets or data.get('type')!='orderbook':raise
            self.invalidate(m);self.rejected[m]+=1
            # Bounded fixed categories; do not preserve untrusted message text.
            reason=str(exc) if str(exc) in ('Invalid book envelope','Invalid price or depth','Crossed or unordered book','Invalid book') else 'malformed_fields'
            self.reject_reasons[m][reason]+=1
            return None
        return {'type':'book','book':b,'diagnostic':self.book(b)}

    def trade(self,t):
        m=t[0]
        if m not in self.previous or m in self.overflow:
            return
        if len(self.pending[m])>=MAX_PENDING:
            self.overflow.add(m);self.pending[m].clear()
        else:
            self.pending[m].append(t)

    def book(self,b):
        m=b['market'];old=self.previous.get(m)
        if old and (b['ts']<=old['ts'] or b['received']<old['received']):
            # Invalidate the baseline; no ambiguous same-ms pair.
            self.invalidate(m)
            return {'status':'nonmonotonic_book_reset'}
        lag=b['received']-b['ts']
        self.previous[m]=b;self.last_seen[m]=b['received']
        pair=pair_metrics(old,b,self.pending[m],m in self.overflow) if old else {'status':'first_book'}
        wall=wall_diagnostic(old,b,self.pending[m],pair) if old else {'status':'first_book','research_flag':False}
        self.pending[m].clear();self.overflow.discard(m)
        if not -MAX_FUTURE<=lag<=MAX_LAG:
            self.latest.pop(m,None);self.last_pair.pop(m,None)
            self.wall.pop(m,None);self.wall_streak.pop(m,None)
            return {'status':'stale_book'}
        self.latest[m]=depth_metrics(b);self.last_pair[m]=pair
        n=min(3,self.wall_streak.get(m,0)+1) if wall['research_flag'] else 0
        self.wall_streak[m]=n
        self.wall[m]={**wall,'consecutive_supported_pairs':n,
                      'persistent_research_flag':n>=3,'promotion_allowed':False}
        self.samples[m]+=1
        return {'status':'observed_unreconciled','depth':self.latest[m],'pair':pair,'wall_research':self.wall[m]}

    def report(self,decision):
        rows=[]
        for m in sorted(self.markets):
            age=decision-self.last_seen[m] if m in self.last_seen else None
            fresh=m in self.latest and age is not None and 0<=age<=MAX_LAG
            rows.append({'market':m,'samples':self.samples[m],'age_ms':age,
                         'status':'observed_unreconciled' if fresh else 'unknown_or_stale',
                         'depth':self.latest[m] if fresh else None,
                         'pair':self.last_pair[m] if fresh else None,
                         'wall_research':self.wall.get(m) if fresh else None,
                         'book_event_at_ms':self.previous[m]['ts'] if fresh else None,
                         'book_received_at_ms':self.last_seen[m] if fresh else None,
                         'rejected_book_events':self.rejected[m],'book_rejection_reasons':dict(self.reject_reasons[m])})
        return rows


async def capture(markets, seconds, raw, *, max_events=MAX_EVENTS, isolate_invalid_books=False):
    if type(max_events) is not int or not 1<=max_events<=2000000:
        raise ValueError('Invalid event budget')
    from websockets.asyncio.client import connect
    from websockets.exceptions import ConnectionClosed
    tracker=Tracker(markets);deadline=time.monotonic()+seconds
    status='duration_limit';count=0;received_count=0
    transport_reason=None;partial_reconcile_allowed=False
    request=[{'ticket':str(uuid.uuid4())},
             {'type':'trade','codes':sorted(markets),'is_only_realtime':True},
             {'type':'orderbook','codes':sorted(markets),'level':0,'is_only_realtime':True},
             {'format':'DEFAULT'}]
    try:
        async with connect(WS_URL,ping_interval=20,ping_timeout=15,
                           open_timeout=10,close_timeout=3,max_queue=256) as ws:
            await ws.send(json.dumps(request))
            while time.monotonic()<deadline and received_count<max_events:
                left=deadline-time.monotonic()
                if left<=0:break
                try:
                    msg=await asyncio.wait_for(ws.recv(),timeout=min(left,45))
                except TimeoutError:
                    status='duration_limit' if time.monotonic()>=deadline else 'receive_timeout'
                    if status=='receive_timeout':
                        transport_reason='receive_timeout';partial_reconcile_allowed=True
                    break
                received=time.time_ns()//1000000;data=json.loads(msg);received_count+=1
                if data.get('type')=='trade':
                    t=parse_trade(data,markets,received);tracker.trade(t)
                    record={'type':'trade','trade':t}
                else:
                    record=tracker.accept_book(data,received,isolate=isolate_invalid_books)
                    if record is None:continue
                raw.write(json.dumps(record,allow_nan=False)+'\n');count+=1
            if received_count>=max_events:status='event_budget'
    except ConnectionClosed as exc:
        status='transport_ended'
        code=exc.rcvd.code if exc.rcvd is not None else None
        transport_reason='missing_close_frame' if code is None else 'close_'+str(code)
        partial_reconcile_allowed=code is None or code in (1001,1011,1012)
    except (OSError,TimeoutError) as exc:
        status='transport_ended'
        transport_reason=type(exc).__name__
        partial_reconcile_allowed=True
    decision=time.time_ns()//1000000
    if count==0:raise RuntimeError('No validated stream observations')
    return {'mode':'orderbook_research_only','termination':status,'event_count':count,
            'decision_at_ms':decision,'rows':tracker.report(decision),
            'transport_reason':transport_reason,'partial_reconcile_allowed':partial_reconcile_allowed,
            'received_event_count':received_count,'rejected_book_events':sum(tracker.rejected.values()),
            'limitations':['Depth reductions can be fills, cancellations or snapshot effects.',
                           'Coincident buy value is an upper bound, not attributed executions.',
                           'Wall flags use same-price coincident buy upper bounds, not proof of fills or spoofing.',
                           'No order IDs, complete sequence, prediction or trade eligibility.',
                           'Single bounded session, no continuous operation.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--markets',default='KRW-BTC',help='Comma-separated KRW markets; max 12')
    p.add_argument('--seconds',type=int,default=120)
    p.add_argument('--output',type=Path,default=Path('orderbook-output'))
    a=p.parse_args()
    markets=set(a.markets.split(','))
    if not 1<=len(markets)<=MAX_MARKETS or not 30<=a.seconds<=900:
        p.error('1..12 markets, 30..900 seconds required')
    if not markets<=set(Upbit().markets()):
        p.error('Unknown KRW market')
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/'events.jsonl').open('x',encoding='utf-8') as raw:
        result=asyncio.run(capture(markets,a.seconds,raw))
    (a.output/'report.json').write_text(json.dumps(result,allow_nan=False),encoding='utf-8')


if __name__=='__main__':
    main()
