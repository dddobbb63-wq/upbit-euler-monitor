"""Predeclared 32-market cross-sectional research replication.

No refitting, replacements or score changes. Historical dates are intentionally
identical to the previous replay; this is not a prospective time holdout.
"""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import os
import time

from surge.market import Upbit,Store,Blocked,utc
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.dynamic_replay import COHORTS,START,END,evaluate
from surge.second_leg_replay import fetch,verified
from surge.readable_snapshot import STABLE

SEED='v9-7-5-cross-sectional-20261202-v1'
COUNT=32
MAX_CALLS=6400
EXCLUDED=frozenset(STABLE|{'KRW-BTC','KRW-EUL'}|{m for ms in COHORTS.values() for m in ms})


def select(markets):
    pool=sorted({m for m in markets if isinstance(m,str) and m.startswith('KRW-')}-EXCLUDED)
    if len(pool)<COUNT:raise ValueError('Insufficient disjoint markets')
    order=sorted(pool,key=lambda m:(sha256((SEED+':'+m).encode()).hexdigest(),m))
    return pool,order[:COUNT]


def digest(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


class ExpandedClient(Upbit):
    def __init__(self):
        super().__init__(spacing=.25)
        self.calls=0
    def get(self,path,**params):
        if self.calls>=MAX_CALLS:raise Blocked('Expanded research logical request budget exhausted')
        self.calls+=1
        return super().get(path,**params)


def write(path,value):
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(value,allow_nan=False),encoding='utf-8')
    temp.replace(path)


def collect(client,store,selected,start,end,root):
    result={}
    for m in selected:
        errors=fetch(client,store,[m],start,end)
        bars,matched,bad=verified(store,m,start,end)
        result[m]={'matched_parent_hours':matched,'mismatched_parent_hours':bad,
                   'verified_m5_bars':len(bars),'expected_m5_slots':(end-start)//300,
                   'errors':errors}
        write(root/'collection.json',{'completed_markets':len(result),'requested_markets':len(selected),
                                      'logical_requests':client.calls,'markets':result})
        print('EXPANDED_MARKET '+json.dumps({'market':m,**result[m],'logical_requests':client.calls}),flush=True)
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('expanded-replay-output'))
    a=p.parse_args();root=a.output;root.mkdir(parents=True,exist_ok=False)
    client=ExpandedClient()
    universe=client.markets()
    pool,selected=select(universe)
    start=int(utc(START).timestamp());end=int(utc(END).timestamp())
    manifest={'mode':'fixed_cross_sectional_research','seed':SEED,'markets':selected,
              'eligible_pool':pool,'excluded':sorted(EXCLUDED),'pool_sha256':digest(pool),
              'selection_sha256':digest(selected),'start_utc':START,'end_utc':END,
              'code_sha':os.environ.get('GITHUB_SHA'),'selected_at_unix':time.time(),
              'logical_request_limit':MAX_CALLS,'promotion_allowed':False}
    write(root/'manifest.json',manifest)
    print('EXPANDED_COHORT '+json.dumps(manifest),flush=True)
    path=root/'research.sqlite3';store=Store(path)
    try:
        quality=collect(client,store,selected,start,end,root)
        store.db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    finally:store.close()
    if not any(x['matched_parent_hours'] for x in quality.values()):
        raise RuntimeError('No verified data')
    with closing(read_only(path)) as db:
        if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid research DB')
        results=evaluate(Archive(db),selected,start,end)
    report={'mode':'disjoint_market_replication_research_only','manifest':manifest,
            'collection':quality,'logical_requests':client.calls,'splits':results,
            'promotion_allowed':False,
            'limitations':['Cross-sectional replication on 32 new current-listed markets; same previously reviewed dates.',
                           'Selection uses deterministic hash of current listing universe, not historical point-in-time membership.',
                           'No replacement of short-history, sparse or failed markets; unknowns retained.',
                           'Parent-hour verification may use later closed aggregate within the historical feature hour; not a live receipt.',
                           'Fixed thresholds, stop scenarios and cooldown; no fitting or live scoring.',
                           'No historical warning metadata, orderbook, trade execution or independent prospective time validation.']}
    write(root/'summary.json',report)
    print('EXPANDED_COLLECTION '+json.dumps({'markets':len(quality),'logical_requests':client.calls,
        'matched_parent_hours':sum(x['matched_parent_hours'] for x in quality.values()),
        'verified_m5_bars':sum(x['verified_m5_bars'] for x in quality.values()),
        'markets_with_errors':sum(bool(x['errors']) for x in quality.values())}),flush=True)
    for name,value in results.items():
        print('EXPANDED_REPLAY '+json.dumps({'split':name,**value},allow_nan=False),flush=True)

if __name__=='__main__':main()
