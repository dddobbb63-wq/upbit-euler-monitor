"""Explicitly retrospective candle-only research dataset; never production history."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime,timezone
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import History,Signal,TARGETS,DAY,HOUR,REPLAY_DELAY,first_open_after,outcome
from surge.feature_comparison import features,NAMES
from surge.ingest import BASE_FRAMES,collect_frames
from surge.market import Store,Upbit,UTC,utc
from surge.research_codec import decode
from surge.event_dataset import cluster
from surge.scoring import evaluate,EULER_AVAILABLE

MODE='retrospective_candle_only'
MAX_MARKETS=12
MAX_DAYS=180
FEATURES=tuple(n for n in NAMES if n not in ('cvd_to_turnover','buy_value_share','component.euler','score'))
REQUIRED=('m15','h1','h4','day')

def verified_labels(history):
    parents={b.t for b in history.frames['h1'][1]}
    ranges=[history.frames[f][2] for f in ('m15','h1')]
    return {t:b for t,b in history.labels.items() if t//HOUR*HOUR in parents
            and all(any(a<=t//HOUR*HOUR and t//HOUR*HOUR+HOUR<=z for a,z in rr) for rr in ranges)}

def feature_row(row,t):
    # Reuse the exact current feature extractor but do not invent live fields.
    record=json.loads(Store.score_records(t,[row])[0][2])
    record['research_features']=decode(record.get('research_features'))
    f=features(record)
    return {k:f[k] for k in FEATURES}

def eligible(row,views,btc):
    return row['replay_eligible_without_warning'] and all(
        not v[f].quality['unverified_intervals'] for v in (views,btc) for f in REQUIRED)

def populate(store,dst,markets,start,end,errors=None):
    if start%HOUR or end%HOUR or not 0<end-start<=MAX_DAYS*DAY or end>EULER_AVAILABLE:
        raise ValueError('Bounded, aligned pre-Euler research range required')
    if not 1<=len(markets)<=MAX_MARKETS or len(set(markets))!=len(markets) or any(
        not re.fullmatch(r'KRW-[A-Z0-9]+',m) or m in ('KRW-BTC','KRW-EUL') for m in markets):
        raise ValueError('Explicit distinct non-reference KRW cohort required')
    dst.executescript("""
        CREATE TABLE replay_samples(as_of INTEGER,market TEXT,simulated_decision REAL,
            candle_eligible INTEGER,baseline REAL,features TEXT NOT NULL,PRIMARY KEY(as_of,market));
        CREATE TABLE replay_outcomes(as_of INTEGER,market TEXT,target TEXT,status TEXT,
            entry INTEGER,exit INTEGER,net_return REAL,PRIMARY KEY(as_of,market,target));
        CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
    """)
    histories={m:History(store,m,start,end) for m in sorted(set(markets)|{'KRW-BTC'})}
    labels={m:verified_labels(histories[m]) for m in markets}
    counts=Counter();coverage=Counter();eligible_count=0
    per_market=defaultdict(Counter);positive_windows=defaultdict(list)
    per_day=defaultdict(Counter)
    for t in range(start,end,HOUR):
        btc=histories['KRW-BTC'].views(t)
        for m in sorted(markets):
            h=histories[m]
            views=h.views(t)
            row=evaluate(m,views,btc,t,issues=h.issues(t)+histories['KRW-BTC'].issues(t))
            ok=eligible(row,views,btc)
            f=feature_row(row,t)
            # Store all candidates, including insufficient data; do not fill gaps with zeros.
            pub=t+REPLAY_DELAY
            dst.execute('INSERT INTO replay_samples VALUES (?,?,?,?,?,?)',
                        (t,m,pub,int(ok),row['score'],json.dumps(f,allow_nan=False)))
            if ok:
                eligible_count+=1
                per_market[m]['eligible']+=1
                per_day[t//DAY]['eligible']+=1
                coverage.update(k for k,v in f.items() if v is not None)
            signal=Signal(t,m,{},ok,first_open_after(pub),published_at=pub)
            for key,(hours,target) in TARGETS.items():
                result=outcome(labels[m],signal,hours,target) if pub+hours*HOUR<=end else None
                status='pending' if pub+hours*HOUR>end else 'unknown' if result is None else 'positive' if result.hit else 'negative'
                if ok:
                    counts[key,status]+=1
                    per_market[m][key,status]+=1
                    per_day[t//DAY][key,status]+=1
                    if status=='positive' and target is not None:
                        positive_windows[m,key].append((signal.entry,result.exit))
                dst.execute('INSERT INTO replay_outcomes VALUES (?,?,?,?,?,?,?)',
                    (t,m,key,status,signal.entry,result.exit if result else None,result.net_return if result else None))
    summary={'schema_version':1,'mode':MODE,'status':'exploratory_only' if eligible_count else 'insufficient_data',
             'start':start,'end':end,'markets':sorted(markets),'samples':len(markets)*(end-start)//HOUR,
             'candle_eligible_rows':eligible_count,'feature_coverage':{k:coverage[k]/eligible_count if eligible_count else None for k in FEATURES},
             'eligible_labels':{k:{s:counts[k,s] for s in ('positive','negative','unknown','pending')} for k in TARGETS},
             'market_summary':{m:{'eligible':per_market[m]['eligible'],
                 'labels':{k:{s:per_market[m][k,s] for s in ('positive','negative','unknown','pending')} for k in TARGETS},
                 'positive_episode_counts':{k:len(cluster(positive_windows[m,k])) for k,(_,goal) in TARGETS.items() if goal is not None}}
                 for m in sorted(markets)},
             'eligible_days':sum(bool(v['eligible']) for v in per_day.values()),
             'positive_days':{k:sum(v[k,'positive']>0 for v in per_day.values()) for k in TARGETS},
             'positive_episode_counts':{k:sum(len(cluster(positive_windows[m,k])) for m in markets) for k,(_,goal) in TARGETS.items() if goal is not None},
             'collection_errors':errors or {},
             'limitations':['Retrospective candles, not archived publications or proven historical data availability.',
                            'Explicit current-symbol cohort; survivorship and selection bias remain.',
                            'Pre-Euler cutoff; Euler template, recorded live score as input and unverified trade flow excluded.',
                            'Historic warning and ticker unavailable; candle-only eligibility is not production eligibility.',
                            'Simulated 30-minute publication delay; entry strictly next 15-minute open.',
                            'No onchain, futures, or cross-exchange features; no live scoring or probability claims.',
                            'Positive episodes merge overlapping entry-to-hit intervals per market and target; not independent events.',
                            'Separate schema; production ML dataset reader must reject this source.']}
    dst.executemany('INSERT INTO metadata VALUES (?,?)',((k,json.dumps(v,allow_nan=False)) for k,v in summary.items()))
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candles',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--end',type=utc,required=True)
    p.add_argument('--days',type=int,choices=range(1,MAX_DAYS+1),required=True)
    p.add_argument('--markets',nargs='+',required=True)
    p.add_argument('--fetch',action='store_true')
    a=p.parse_args()
    end=int(a.end.timestamp())
    start=end-a.days*DAY
    if a.candles.resolve()==a.output.resolve() or end%HOUR or end>EULER_AVAILABLE or end>datetime.now(UTC).timestamp():
        p.error('Distinct paths and completed pre-Euler UTC hour required')
    if not 1<=len(a.markets)<=MAX_MARKETS or len(set(a.markets))!=len(a.markets) or any(
        not re.fullmatch(r'KRW-[A-Z0-9]+',m) or m in ('KRW-BTC','KRW-EUL') for m in a.markets):
        p.error('Invalid market cohort')
    if a.fetch and a.candles.exists():
        p.error('Fetch requires a new research-only candle archive')
    if not a.fetch and not a.candles.is_file():p.error('Existing candle archive required')
    if any(Path(str(a.output)+s).exists() for s in ('-wal','-shm','-journal')):p.error('Close output database')
    errors={}
    if a.fetch:
        store=Store(a.candles)
        try:
            errors=collect_frames(Upbit(),store,end,[(m,f) for m in sorted(set(a.markets)|{'KRW-BTC'}) for f in BASE_FRAMES],start)
        finally:store.close()
    from surge.event_dataset import Archive
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as tmp:
        path=Path(tmp)/'replay.sqlite3'
        with closing(read_only(a.candles)) as source,closing(sqlite3.connect(path)) as dst:
            source.execute('BEGIN')
            result=populate(Archive(source),dst,a.markets,start,end,errors)
            dst.commit()
            if dst.execute('PRAGMA integrity_check').fetchone()!=('ok',):raise ValueError('Integrity failure')
        path.replace(a.output)
    print(json.dumps(result,allow_nan=False))

if __name__=='__main__':main()
