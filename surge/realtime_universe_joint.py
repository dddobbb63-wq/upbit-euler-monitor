"""Whole-market single-socket flow/book pilot with bounded verification.
Every listed market gets a row; unchecked data is not a negative signal.
"""
import argparse
import asyncio
from collections import Counter
import json
import math
from pathlib import Path
import time
import uuid
from surge.market import Upbit
from surge.orderbook_research import capture
from surge.realtime_trades import Tape,report,MINUTE
from surge.realtime_reconcile import reconcile,MAX_MARKETS,MAX_EXPANDED_MARKETS,EXPANDED_START_BUDGET_MS
from surge.realtime_joint import combine
from surge.realtime_universe_smoke import InventorySink
from surge.realtime_rotation import atomic,plan

MAX_EVENTS=2000000
MAX_SECONDS=3000

def event_budget(seconds):
    if type(seconds) is not int or not 90<=seconds<=MAX_SECONDS:raise ValueError('Invalid duration')
    return min(MAX_EVENTS,max(600000,seconds*600))

class TapeSink(InventorySink):
    def __init__(self,markets,tape,heartbeat=None):
        super().__init__(markets)
        self.tape=tape;self.session=str(uuid.uuid4())
        self.first=self.last=None;self.unique=0
        self.heartbeat=heartbeat;self.last_flush=time.monotonic();self.events=0
    def write(self,line):
        event=json.loads(line)
        if event['type']=='trade':
            t=tuple(event['trade'])
            if t[0] not in self.markets:raise ValueError('Unexpected trade market')
            if self.tape.add(t,self.session):
                self.first=t[3] if self.first is None else min(self.first,t[3])
                self.last=t[3] if self.last is None else max(self.last,t[3])
                self.unique+=1
        super().write(line);self.events+=1
        if time.monotonic()-self.last_flush>=30:
            self.tape.db.commit();self.last_flush=time.monotonic()
            if self.heartbeat is not None:atomic(self.heartbeat,{'status':'capturing','updated_at':time.time(),'accepted_events':self.events,'unique_trades':self.unique})

def verification_plan(trade,book,observations,limit,slot):
    if type(limit) is not int or not 1<=limit<=MAX_EXPANDED_MARKETS or type(slot) is not int or slot<0:
        raise ValueError('Invalid verification budget')
    rows={r['market']:r for r in trade['rows']};books={r['market']:r for r in book['rows']}
    if len(rows)!=len(trade['rows']) or len(books)!=len(book['rows']) or set(rows)!=set(books) or set(rows)!=set(observations):
        raise ValueError('Incomplete universe ledger')
    # Reserve at least 25% for deterministic rotating coverage, including thin markets.
    names=sorted(rows);reserve=min(len(names),max(1,limit//4))
    start=(slot*reserve)%len(names)
    rotating=(names[start:]+names[:start])[:reserve]
    def key(m):
        w=rows[m]['windows'];b=books[m]
        wall=(b.get('wall_research') or {}).get('persistent_research_flag') is True
        votes=0;acc=[]
        for x in w.values():
            if x.get('status')!='observed_unreconciled':continue
            a=x.get('growth_acceleration');share=x.get('buy_value_share');cvd=x.get('cvd_krw')
            if all(type(v) in (int,float) and math.isfinite(v) for v in (a,share,cvd)) and x.get('meets_research_value_floor') and a>0 and share>=.60 and cvd>0:
                votes+=1;acc.append(min(a,100))
        return (-votes,-int(wall),-max(acc,default=0),-observations[m]['trade_events'],m)
    # Separate limited exploration lane for observed positive but sparse recent flow.
    # Missing buckets are NOT assumed zero, and REST must confirm any signal.
    def sparse_key(m):
        x=rows[m].get('sparse_screen',{}).get('3',{})
        share=x.get('buy_share');value=x.get('turnover_krw',0);cvd=x.get('cvd_krw',0)
        eligible=(type(share) in (float,int) and share>=.60 and value>=3_000_000 and cvd>0
                  and x.get('trade_count',0)>=10 and 0<x.get('observed_minutes',0)<3)
        return (-int(eligible),-cvd if eligible else 0,m)
    remaining=[m for m in names if m not in rotating]
    available=max(0,limit-reserve);sparse_limit=available//4
    sparse=[m for m in sorted(remaining,key=sparse_key) if sparse_key(m)[0]<0][:sparse_limit]
    candidates=sorted((m for m in remaining if m not in sparse),key=key)[:available-len(sparse)]
    # Interleave the reserved rotation and sparse lanes before a deadline can starve them.
    # Legacy <=24 path unchanged; expanded path gets deterministic fair service.
    selected=candidates+sparse+rotating
    if limit>MAX_MARKETS:
        selected=[]
        for i in range(max(map(len,(candidates,sparse,rotating)))):
            for lane in (candidates,rotating,sparse):
                if i<len(lane):selected.append(lane[i])
    return {'selected':selected,'candidate_markets':candidates,'sparse_markets':sparse,'rotation_markets':rotating,
            'limit':limit,'slot':slot}

def assemble(client,sink,book,limit,slot,clock=lambda:time.time_ns()//1000000):
    coverage=sink.summary(book);obs=coverage['rows']
    result={'mode':'whole_universe_joint_research_v1','coverage':coverage,'unique_trades':sink.unique,
            'promotion_allowed':False,'complete_trade_coverage_proven':False}
    partial=(book['termination'] in ('transport_ended','receive_timeout') and
             book.get('partial_reconcile_allowed') is True)
    if (book['termination']!='duration_limit' and not partial) or sink.first is None:
        return {**result,'status':'incomplete_capture','trade':None,'checked':None,'book':book,'joint':None,
                'rows':[{'market':m,'status':'capture_unverified','flow_flags':None,'wall_flag':None} for m in sorted(obs)]}
    tr=report(sink.tape,sink.markets,sink.session,sink.first,sink.last,book['decision_at_ms'],widths=(1,3,5,15))
    if partial and tr['closed_end_ms'] <= ((sink.first+MINUTE-1)//MINUTE)*MINUTE:
        return {**result,'status':'incomplete_capture','trade':tr,'checked':None,'book':book,'joint':None,
                'rows':[{'market':m,'status':'capture_unverified','flow_flags':None,'wall_flag':None} for m in sorted(obs)]}
    select=verification_plan(tr,book,obs,limit,slot)
    extra={'deadline_ms':tr['decision_at_ms']+EXPANDED_START_BUDGET_MS,'clock_ms':clock} if limit>MAX_MARKETS else {}
    checked=reconcile(client,sink.tape.db,tr,limit=limit,selection=select['selected'],**extra)
    if partial:
        # Verify only fully elapsed observed minutes in this interrupted session.
        # Never combine stale book evidence or present a failed capture as successful.
        return {**result,'status':'partial_capture_diagnostic','trade':tr,'checked':checked,
                'book':book,'joint':None,'verification_plan':select,
                'rows':[{'market':m,'status':'capture_unverified','flow_flags':None,'wall_flag':None} for m in sorted(obs)]}
    joint=combine(tr,checked,book,clock())
    return {**result,'status':'diagnostic','trade':tr,'checked':checked,'book':book,'joint':joint,
            'verification_plan':select,'rows':joint['rows']}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--seconds',type=int,default=120);p.add_argument('--limit',type=int,default=8)
    p.add_argument('--slot',type=int,default=0);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if not 90<=a.seconds<=MAX_SECONDS or not 1<=a.limit<=MAX_EXPANDED_MARKETS or a.slot<0:p.error('90..3000s, 1..48 checks, nonnegative slot')
    markets=plan(list(Upbit().markets()),0)['universe']
    if not 1<=len(markets)<=500:raise ValueError('Inventory exceeds pilot budget')
    a.output.mkdir(parents=True,exist_ok=False)
    heartbeat=a.output/'heartbeat.json'
    atomic(heartbeat,{'status':'capturing','updated_at':time.time(),'market_count':len(markets)})
    tape=Tape(a.output/'tape.sqlite3');sink=TapeSink(markets,tape,heartbeat)
    try:
        b=asyncio.run(capture(set(markets),a.seconds,sink,max_events=event_budget(a.seconds),isolate_invalid_books=True))
        atomic(heartbeat,{'status':'reconciling','updated_at':time.time(),'unique_trades':sink.unique})
        result=assemble(Upbit(),sink,b,a.limit,a.slot)
        atomic(a.output/'report.json',result)
    except Exception as exc:
        atomic(heartbeat,{'status':'failed','updated_at':time.time(),'reason':type(exc).__name__})
        raise
    finally:tape.close()
    j=result['joint'];c=result['checked'];tr=result['trade']
    summary={'status':result['status'],'market_count':len(markets),'event_count':b['event_count'],
             'termination':b['termination'],'transport_reason':b.get('transport_reason'),
             'partial_reconcile_allowed':b.get('partial_reconcile_allowed',False),'unique_trades':sink.unique,'observations':result['coverage']['states'],
             'received_event_count':b['received_event_count'],'rejected_book_events':b['rejected_book_events'],
             'markets_with_rejected_books':sum(r['rejected_book_events']>0 for r in b['rows']),
             'book_rejections_by_market':{r['market']:r['book_rejection_reasons'] for r in b['rows'] if r['rejected_book_events']},
             'observed_window_counts':{w:sum(r['windows'][w]['status']=='observed_unreconciled' for r in tr['rows']) if tr else 0 for w in ('1','3','5','15')},
             'rest_checked':sum(r['status']=='checked' for r in c['rows']) if c else 0,
             'matched_minutes':sum(r.get('counts',{}).get('aggregate_match',0) for r in c['rows']) if c else 0,
             'joint_counts':j['counts'] if j else {},'promotion_allowed':False}
    summary['checked_15m_windows']=sum((r.get('accumulation_research') or {}).get('15',{}).get('status')=='aggregate_checked_research' for r in c['rows']) if c else 0
    summary['capture_budget']=event_budget(a.seconds)
    summary['verification_limit']=a.limit
    summary['verification_stop_reason']=c.get('verification_stop_reason') if c else None
    atomic(a.output/'summary.json',summary)
    atomic(heartbeat,{'status':'completed' if result['status']=='diagnostic' and summary['matched_minutes'] else 'incomplete','updated_at':time.time(),'summary':summary})
    print('UNIVERSE_JOINT '+json.dumps(summary,allow_nan=False),flush=True)
    if result['status']!='diagnostic' or not summary['rest_checked'] or not summary['matched_minutes']:
        raise RuntimeError('Incomplete pipeline evidence')
if __name__=='__main__':main()
