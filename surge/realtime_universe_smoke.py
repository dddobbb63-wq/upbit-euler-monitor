"""Whole-list simultaneous subscription smoke, not full-depth completeness."""
import argparse
import asyncio
from collections import Counter
import json
from pathlib import Path
import time
from surge.market import Upbit
from surge.orderbook_research import capture
from surge.realtime_rotation import atomic,plan

class InventorySink:
    """Bounded memory; count validated events without retaining raw messages."""
    def __init__(self,markets):
        self.markets=set(markets);self.trade=Counter();self.book=Counter()
    def write(self,line):
        r=json.loads(line)
        if r['type']=='trade':
            m=r['trade'][0];counter=self.trade
        elif r['type']=='book':
            m=r['book']['market'];counter=self.book
        else:raise ValueError('Unexpected stream event')
        if m not in self.markets:raise ValueError('Unexpected market')
        counter[m]+=1
    def summary(self,report):
        if set(r['market'] for r in report['rows'])!=self.markets or len(report['rows'])!=len(self.markets):
            raise ValueError('Incomplete inventory ledger')
        if sum(self.trade.values())+sum(self.book.values())!=report['event_count']:
            raise ValueError('Event count mismatch')
        rows={m:{'trade_events':self.trade[m],'book_events':self.book[m],
                 'state':'both_observed' if self.trade[m] and self.book[m] else 'book_only' if self.book[m] else 'trade_only' if self.trade[m] else 'unobserved'}
              for m in sorted(self.markets)}
        return {'mode':'whole_universe_subscription_smoke','market_count':len(rows),
                'termination':report['termination'],'event_count':report['event_count'],
                'states':dict(Counter(r['state'] for r in rows.values())),'rows':rows,
                'promotion_allowed':False,'complete_trade_coverage_proven':False,
                'limitations':['One bounded public subscription; missing messages are not proof of no trade.',
                               'Event cap, rate limits or transport errors may terminate before duration.',
                               'No continuous hosting or production score.']}
def main():
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=int,default=30)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if not 30<=a.seconds<=120:p.error('30..120 seconds')
    markets=plan(list(Upbit().markets()),0)['universe']
    if len(markets)>500:raise ValueError('Inventory exceeds pilot budget')
    sink=InventorySink(markets)
    start=time.monotonic()
    raw=asyncio.run(capture(set(markets),a.seconds,sink,isolate_invalid_books=True))
    result=sink.summary(raw)
    result['rejected_book_events']=raw['rejected_book_events']
    result['received_event_count']=raw['received_event_count']
    result['elapsed_seconds']=time.monotonic()-start
    atomic(a.output,result)
    print('UNIVERSE_WS '+json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
    if result['termination']!='duration_limit' or not result['states'].get('both_observed'):raise RuntimeError('No simultaneous trade/book observation')
if __name__=='__main__':main()
