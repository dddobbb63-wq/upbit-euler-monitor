"""Leakage-aware ML dataset, with a frozen train-only feature transform."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
from itertools import groupby
import json
import math
from pathlib import Path
import sqlite3
from statistics import median
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import DAY,HOUR,TARGETS,first_open_after
from surge.event_dataset import VERSION
from surge.feature_comparison import features,NAMES

SCHEMA_VERSION=1
FEATURES=tuple(n for n in NAMES if n not in ('cvd_to_turnover',))
MIN_COVERAGE=.7
MIN_TRAIN_POS=100
MIN_TRAIN_NEG=100
MIN_TRAIN_DAYS=30
EMBARGO=DAY

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def partition(pub,start,validation,holdout,end):
    # Conservative 24h purge even for the shorter objectives.
    for name,a,b in (('train',start,validation),('validation',validation,holdout),('holdout',holdout,end)):
        if a<=pub<b:
            return name if pub+EMBARGO<=b else 'purged'
    return 'outside'

def fit_transform(rows):
    """Only known-outcome TRAIN rows may be passed in; no validation/test fitting."""
    values=defaultdict(list)
    n=0
    for f in rows:
        n+=1
        for k in FEATURES:
            if finite(f.get(k)):
                values[k].append(f[k])
    selected={}
    for k in FEATURES:
        v=values[k]
        if n and len(v)/n>=MIN_COVERAGE:
            center=median(v)
            scale=median(abs(x-center) for x in v)
            # Constant features retain an explicit missingness indicator.
            selected[k]={'median':center,'scale':scale if scale>0 else 1.,
                         'train_coverage':len(v)/n}
    return {'train_rows':n,'features':selected,
            'columns':[c for k in selected for c in (k,k+'.missing')]}

def transform(raw,spec):
    result=[]
    for k,p in spec['features'].items():
        x=raw.get(k)
        present=finite(x)
        value=(x-p['median'])/p['scale'] if present else 0.
        if not math.isfinite(value):
            raise ValueError('Nonfinite transformed value')
        result.extend((max(-20.,min(20.,value)),0 if present else 1))
    return result

def prepare(src,dst,target,start,validation,holdout,end):
    if target not in TARGETS or not start<validation<holdout<end:
        raise ValueError('Invalid target or split ordering')
    if any(x%HOUR for x in (start,validation,holdout,end)):
        raise ValueError('Split cutoffs must be hour-aligned')
    if any(b-a<=EMBARGO for a,b in zip((start,validation,holdout),(validation,holdout,end))):
        raise ValueError('Every split must exceed embargo')
    meta={k:json.loads(v) for k,v in src.execute('SELECT key,value FROM metadata')}
    if (meta.get('schema_version')!=VERSION or meta.get('mode')!='research_only_confirmed_git_push'
            or not meta['start']<=start<end<=meta['end']):
        raise ValueError('Incompatible source or time range')
    dst.executescript("""
      CREATE TABLE samples (as_of INTEGER,market TEXT,published REAL,reference TEXT,split TEXT,
        baseline REAL,features TEXT NOT NULL,PRIMARY KEY(as_of,market));
      CREATE TABLE outcomes (as_of INTEGER,market TEXT,status TEXT,label INTEGER,entry INTEGER,exit INTEGER,
        net_return REAL,PRIMARY KEY(as_of,market));
      CREATE TABLE metadata (key TEXT PRIMARY KEY,value TEXT NOT NULL);
      CREATE INDEX samples_split ON samples(split,published);
    """)
    counts=defaultdict(Counter)
    excluded=Counter()
    days=defaultdict(set)
    sql="""SELECT o.as_of,o.market,o.published,o.available,o.reference,o.features,
             l.status,l.entry,l.exit,l.net_return FROM observations o
             LEFT JOIN labels l ON l.market=o.market AND l.as_of=o.as_of AND l.target=?
             WHERE o.published>=? AND o.published<? ORDER BY o.as_of,o.market"""
    for t,group in groupby(src.execute(sql,(target,start,end)),key=lambda r:r[0]):
        rows=list(group)
        identities={(r[2],r[4]) for r in rows}
        if len(identities)!=1:
            raise ValueError('Mixed publication identity')
        pub,ref=next(iter(identities))
        if not finite(pub) or not isinstance(ref,str) or not ref or any(not finite(r[3]) or not t<=r[3]<=pub for r in rows):
            raise ValueError('Invalid chronology')
        split=partition(pub,start,validation,holdout,end)
        if split in ('purged','outside'):
            excluded[split]+=len(rows)
            continue
        for _,market,_,_,_,payload,status,entry,exit_,net in rows:
            row=json.loads(payload)
            if market in ('KRW-BTC','KRW-EUL') or row.get('signal_eligible') is not True:
                excluded['ineligible_or_reference']+=1
                continue
            base=row.get('score')
            if not finite(base) or not 0<=base<=100:
                excluded['missing_baseline']+=1
                continue
            status=status or 'unknown'
            if status not in ('positive','negative','unknown','pending'):
                raise ValueError('Invalid label status')
            if status in ('positive','negative'):
                if (entry!=first_open_after(pub) or not finite(exit_) or not entry<exit_<=pub+TARGETS[target][0]*HOUR
                        or not finite(net)):
                    raise ValueError('Invalid known outcome chronology')
                label=int(status=='positive')
            else:
                label=None
                exit_=net=None
            f=features(row)
            raw={k:f[k] if finite(f[k]) else None for k in FEATURES}
            dst.execute('INSERT INTO samples VALUES (?,?,?,?,?,?,?)',
                        (t,market,pub,ref,split,base,json.dumps(raw,allow_nan=False)))
            dst.execute('INSERT INTO outcomes VALUES (?,?,?,?,?,?,?)',
                        (t,market,status,label,entry,exit_,net))
            counts[split][status]+=1
            if label is not None:
                days[split].add(int(pub//DAY))
    spec=fit_transform(json.loads(f) for (f,) in dst.execute(
        "SELECT s.features FROM samples s JOIN outcomes o USING(as_of,market) WHERE s.split='train' AND o.label IS NOT NULL"))
    train=counts['train']
    readiness=(train['positive']>=MIN_TRAIN_POS and train['negative']>=MIN_TRAIN_NEG
        and len(days['train'])>=MIN_TRAIN_DAYS and bool(spec['features']))
    result={'schema_version':SCHEMA_VERSION,'mode':'ml_research_only','target':target,
        'status':'training_candidate' if readiness else 'insufficient_training_data',
        'split_boundaries':{'start':start,'validation':validation,'holdout':holdout,'end':end},
        'embargo_seconds':EMBARGO,'feature_names':list(FEATURES),'transform':spec,
        'counts':{s:{k:counts[s][k] for k in ('positive','negative','unknown','pending')} for s in ('train','validation','holdout')},
        'known_outcome_days':{s:len(days[s]) for s in ('train','validation','holdout')},
        'excluded':dict(excluded),'minimum_train':{'positive':MIN_TRAIN_POS,'negative':MIN_TRAIN_NEG,'days':MIN_TRAIN_DAYS,'coverage':MIN_COVERAGE},
        'limitations':['Only archived confirmed Upbit features; external venue and onchain joins not included.',
          'Eligibility and baseline known at publication; market ID, timestamps, outcomes and split are not model inputs.',
          'Missing raw values stay null; train-known-only medians, MAD scaling, clipping and missing indicators.',
          'Unknown and pending outcomes remain separate, never train negatives.',
          'Labels reconstructed from verified historical candles; exact historical ingestion availability not recorded.',
          'Fixed time partitions, 24h horizon purge, not proof of independence or statistical significance.',
          'No model fitted, no performance claims, no production change.']}
    dst.executemany('INSERT INTO metadata VALUES (?,?)',((k,json.dumps(v,allow_nan=False)) for k,v in result.items()))
    return result

def build(source,destination,target,start,validation,holdout,end):
    if not source.is_file() or source.resolve()==destination.resolve() or end>datetime.now(timezone.utc).timestamp():
        raise ValueError('Distinct existing source and completed evaluation window required')
    if any(Path(str(destination)+s).exists() for s in ('-wal','-shm','-journal')):
        raise ValueError('Close destination first')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path=Path(temp)/'ml.sqlite3'
        with closing(read_only(source)) as src,closing(sqlite3.connect(path)) as dst:
            src.execute('BEGIN')
            result=prepare(src,dst,target,start,validation,holdout,end)
            dst.commit()
            if dst.execute('PRAGMA integrity_check').fetchone()!=('ok',):
                raise ValueError('Dataset integrity check failed')
        path.replace(destination)
    return result

def stamp(value):
    d=datetime.fromisoformat(value)
    if d.tzinfo is None:raise ValueError('Explicit timezone required')
    return int(d.timestamp()) if d.timestamp().is_integer() else d.timestamp()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('research/event_dataset.sqlite3'))
    p.add_argument('--output',type=Path,default=Path('research/ml_dataset.sqlite3'))
    p.add_argument('--target',choices=TARGETS,default='4h_5pct')
    for k in ('start','validation','holdout','end'):
        p.add_argument('--'+k,type=stamp,required=True)
    a=p.parse_args()
    result=build(a.dataset,a.output,a.target,a.start,a.validation,a.holdout,a.end)
    print(json.dumps({k:result[k] for k in ('status','counts','known_outcome_days','excluded')},indent=2))

if __name__=='__main__':main()
