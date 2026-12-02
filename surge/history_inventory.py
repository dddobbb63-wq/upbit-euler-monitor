"""Inventory verified history; never report candle coverage as prospective evidence."""
import argparse
from collections import defaultdict
from contextlib import closing
from pathlib import Path
import json
import os
import sqlite3
import time

from surge.archive import read_only,restore
from surge.market import iso,utc
from surge.shadow_auto_eval import api,runs,artifacts,download,members,COLLECT_PATH

DAY=86400
HOUR=3600
FRAMES={'m5':300,'m15':900,'h1':3600,'h4':14400,'day':86400}


def inventory(db,end,days=90):
    if type(end) is not int or end%HOUR or not 1<=days<=365:
        raise ValueError('Invalid inventory period')
    start=end-days*DAY
    publication=db.execute("""SELECT p.as_of,p.published_at,COUNT(s.market)
        FROM publications p JOIN scores s ON s.as_of=p.as_of
        WHERE p.as_of>=? AND p.as_of<? GROUP BY p.as_of,p.published_at""",
        (start,end)).fetchall()
    valid=[(t,n) for t,p,n in publication if t<=utc(p).timestamp()<end]
    frames={}
    for name,step in FRAMES.items():
        lo=(start+step-1)//step*step;hi=end//step*step
        slots=(hi-lo)//step
        actual=dict(db.execute("""SELECT market,COUNT(*) FROM candles WHERE frame=?
            AND t>=? AND t<? GROUP BY market""",(name,lo,hi)))
        intervals=defaultdict(list)
        for m,a,b in db.execute("""SELECT market,start,end FROM coverage WHERE frame=?
            AND end>? AND start<? ORDER BY market,start""",(name,lo,hi)):
            left=max(lo,(a+step-1)//step*step);right=min(hi,b//step*step)
            if right<=left:continue
            rr=intervals[m]
            if rr and left<=rr[-1][1]:rr[-1]=(rr[-1][0],max(rr[-1][1],right))
            else:rr.append((left,right))
        covered={m:sum((b-a)//step for a,b in rr) for m,rr in intervals.items()}
        markets=actual.keys()|covered.keys()
        frames[name]={'expected_slots_per_full_period':slots,'markets_with_rows':len(actual),
            'markets_with_coverage':len(covered),'markets_with_full_range':sum(v==slots for v in covered.values()),
            'markets_with_full_observed_bars':sum(actual.get(m,0)==slots and covered.get(m,0)==slots for m in markets),
            'by_market':{m:{'observed_bars':actual.get(m,0),'covered_slots':covered.get(m,0)} for m in sorted(markets)}}
    return {'mode':'history_inventory_only','start_utc':iso(start),'end_utc':iso(end),
            'days':days,'expected_hourly_cohorts':days*24,
            'published_cohorts_in_window':len(valid),
            'published_market_rows':sum(n for _,n in valid),
            'published_days':len({t//DAY for t,_ in valid}),
            'unacknowledged_score_hours':db.execute("""SELECT COUNT(DISTINCT s.as_of)
                FROM scores s LEFT JOIN publications p ON p.as_of=s.as_of
                WHERE s.as_of>=? AND s.as_of<? AND p.as_of IS NULL""",(start,end)).fetchone()[0],
            'frames':frames,'microstructure_history':'not_in_verified_candle_archive',
            'limitations':['Coverage ranges are collector assertions, not a check of every label or historical revision.',
                           'Missing bars may be no-trade or missing data; no invented observations.',
                           'No historical orderbook or real-time arrival reconstruction from OHLCV.',
                           'Publication counts do not establish prospective performance or point-in-time eligibility.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--workdir',type=Path,required=True)
    a=p.parse_args();repo=os.environ['GITHUB_REPOSITORY']
    meta=api(f'repos/{repo}');branch=meta['default_branch'];rid=meta['id']
    a.workdir.mkdir(parents=True,exist_ok=True)
    for r in runs(repo,'collect.yml',branch,rid,COLLECT_PATH,30):
        aa=artifacts(repo,r,r'surge-history-verified-\d+',250*1024*1024)
        if not aa:continue
        art,z=download(repo,max(aa,key=lambda x:x['id']),r,rid,250*1024*1024)
        bundle=a.workdir/'bundle';bundle.mkdir(exist_ok=False)
        for n,data in members(z,{'history.sqlite3':1024*1024*1024,'manifest.json':65536}).items():
            (bundle/n).write_bytes(data)
        dbpath=a.workdir/'history.sqlite3'
        manifest=restore(bundle,dbpath,'branch-'+branch)
        end=int(time.time())//HOUR*HOUR
        with closing(read_only(dbpath)) as db:
            result=inventory(db,end)
        result.update(artifact_id=art['id'],archive_sha256=manifest['sha256'],
                      archive_created_at=manifest['created_at_utc'],latest_score_ts=manifest['latest_score_ts'])
        break
    else:
        result={'mode':'history_inventory_only','status':'no_verified_backup'}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('HISTORY_INVENTORY '+json.dumps({**result,'frames':{n:{k:v for k,v in f.items() if k!='by_market'}
        for n,f in result.get('frames',{}).items()}}),flush=True)
    if result.get('status')=='no_verified_backup':raise RuntimeError('No verified backup')


if __name__=='__main__':main()
