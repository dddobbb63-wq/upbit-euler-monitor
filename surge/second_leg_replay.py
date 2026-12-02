"""Bounded 90-day candle-only research replay with frozen market selection.

Historical warning metadata, original receipt times, and historical orderbooks are
not reconstructed. Results cannot promote a production model.
"""
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
import time

from surge.market import Upbit,Store,FRAMES,fetch_frame,Blocked,iso
from surge.ingest import subframe_mismatches
from surge.continuation_research import candle_pattern
from surge.backtest import net_return
from surge.readable_snapshot import STABLE

DAY=86400
HOUR=3600
STEP=300
HORIZON=4*HOUR
DELAY=300
TARGET=.05
CASES={'KRW-UP2','KRW-POD','KRW-BLEND'}
SEED='v9-7-frozen-cohort-20261202'
SAMPLE=8
MAX_CALLS=2200


class BudgetClient(Upbit):
    def __init__(self):
        super().__init__(spacing=.22)
        self.calls=0
    def get(self,path,**params):
        if self.calls>=MAX_CALLS:
            raise Blocked('Research logical request budget exhausted')
        self.calls+=1
        return super().get(path,**params)


def cohort(markets):
    markets=set(markets)
    pool=markets-STABLE-CASES-{'KRW-BTC','KRW-EUL'}
    random_order=sorted(pool,key=lambda m:(sha256((SEED+':'+m).encode()).hexdigest(),m))
    return {'hash_sample':sorted(random_order[:SAMPLE]),'known_cases':sorted(markets&CASES)}


def fetch(client,store,markets,start,end):
    errors={}
    for m in markets:
        for frame in ('h1','m5'):
            try:
                for bars,coverage in fetch_frame(client,m,frame,end,start,store.ranges(m,frame),max_pages=220):
                    store.save_page(m,frame,bars,coverage)
            except Blocked:
                raise
            except (OSError,ValueError,RuntimeError,KeyError) as e:
                errors[f'{m}:{frame}']=str(e)
    return errors


def verified(store,m,start,end):
    parents=store.bars(m,'h1',start,end)
    children=store.bars(m,'m5',start,end)
    pr=store.ranges(m,'h1');cr=store.ranges(m,'m5')
    bad={t for t,_ in subframe_mismatches('h1','m5',parents,children,pr,cr,start,end)}
    good={b.t for b in parents if b.t not in bad
          and all(any(a<=b.t and b.t+HOUR<=z for a,z in rr) for rr in (pr,cr))}
    return {b.t:b for b in children if b.t//HOUR*HOUR in good},len(good),len(bad)


def label(bars,decision):
    entry=(decision//STEP+1)*STEP
    end=decision+HORIZON
    path=[bars.get(t) for t in range(entry,end,STEP)]
    if not path or any(b is None for b in path):return None
    price=path[0].open
    hit=next((i for i,b in enumerate(path) if b.high>=price*(1+TARGET)),None)
    active=path if hit is None else path[:hit+1]
    exit_price=path[-1].close if hit is None else price*(1+TARGET)
    return {'positive':hit is not None,'net_return':net_return(price,exit_price),
            'adverse_excursion':min(b.low/price-1 for b in active)}


def stats(items):
    known=[o for o in items if o is not None];n=len(items)
    p=sum(o['positive'] for o in known);u=n-len(known)
    return {'opportunities':n,'positive':p,'negative':len(known)-p,'unknown':u,
            'known_event_rate':p/len(known) if known else None,
            'event_rate_bounds':[p/n,(p+u)/n] if n else None,
            'label_coverage':len(known)/n if n else None,
            'mean_net_return':mean(o['net_return'] for o in known) if known else None,
            'mean_adverse_excursion':mean(o['adverse_excursion'] for o in known) if known else None}


def evaluate(store,markets,start,end):
    boundaries=[start,start+(end-start)*3//(5*HOUR)*HOUR,
                start+(end-start)*4//(5*HOUR)*HOUR,end]
    parts=list(zip(('development','validation','holdout'),boundaries,boundaries[1:]))
    groups=defaultdict(list);quality={};status=defaultdict(Counter)
    for m in markets:
        bars,good,bad=verified(store,m,start,end)
        quality[m]={'matched_parent_hours':good,'mismatched_parent_hours':bad,
                    'observed_verified_m5_bars':len(bars),'expected_m5_slots':(end-start)//STEP}
        for name,a,b in parts:
            for t in range(a+HOUR,b-HORIZON-DELAY+1,HOUR):
                # Both the feature window and the full label horizon lie in
                # the same temporal split. No fit or threshold search.
                past=[bars.get(k) for k in range(t-HOUR,t,STEP)]
                r=candle_pattern(None if any(x is None for x in past) else past,t)
                status[name][r['status']]+=1
                if r.get('impulse_return',0)<.05:continue
                o=label(bars,t+DELAY)
                groups[name,'all_first_leg'].append(o)
                if r['status']=='second_leg_research_watch':
                    groups[name,'second_leg_watch'].append(o)
                else:groups[name,'first_leg_without_watch'].append(o)
    return {'markets':markets,'coverage':quality,
            'splits':{name:{'start_utc':iso(a),'end_utc':iso(b),'pattern_counts':dict(status[name]),
                           'comparison':{g:stats(groups[name,g]) for g in
                               ('all_first_leg','second_leg_watch','first_leg_without_watch')}}
                      for name,a,b in parts}}


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('second-leg-output'))
    p.add_argument('--days',type=int,choices=(90,),default=90);a=p.parse_args()
    root=a.output;root.mkdir(exist_ok=False,parents=True)
    client=BudgetClient()
    markets=cohort(client.markets())
    end=int(time.time())//HOUR*HOUR;start=end-a.days*DAY
    (root/'cohort.json').write_text(json.dumps({'seed':SEED,'cohorts':markets,'start_utc':iso(start),'end_utc':iso(end)}))
    store=Store(root/'research.sqlite3')
    try:
        errors=fetch(client,store,markets['hash_sample']+markets['known_cases'],start,end)
        result={'mode':'retrospective_candle_only_research','cohort_seed':SEED,
                'start_utc':iso(start),'end_utc':iso(end),'logical_api_requests':client.calls,
                'errors':errors,'cohorts':{n:evaluate(store,ms,start,end) for n,ms in markets.items()},
                'assumed_publication_delay_seconds':DELAY,'target':TARGET,'horizon_seconds':HORIZON,
                'promotion_allowed':False,
                'limitations':['Current-listing hash sample has survivorship bias; known cases are separate.',
                               'Historical metadata, live eligibility and actual publication timing unavailable.',
                               'Only full observed 5m paths under matched h1 aggregates are labelled; sparse bars unknown.',
                               'Known event rates may be selection biased; overlapping hourly outcomes not independent.',
                               'Adverse excursion includes full hit candle, which may overstate pre-exit drawdown.',
                               'No threshold fitting, actual orders, historical microstructure, or live promotion.']}
        (root/'summary.json').write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
        for n,data in result['cohorts'].items():
            print('SECOND_LEG_REPLAY '+json.dumps({'cohort':n,**data},allow_nan=False),flush=True)
        print('SECOND_LEG_COLLECTION '+json.dumps({'logical_api_requests':client.calls,'errors':errors}),flush=True)
        if not any(v['matched_parent_hours'] for data in result['cohorts'].values() for v in data['coverage'].values()):
            raise RuntimeError('No verified candle coverage')
    finally:store.close()

if __name__=='__main__':main()
