"""Research-only point-in-time dataset derived from confirmed Surge publications."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
import math
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import TARGETS, DAY, HOUR, STEP, Signal, archived_label_bars, first_open_after, outcome
from surge.market import Store, UTC, utc
from surge.research_codec import decode

VERSION = 1
LEADS = (1, 3, 6, 12, 24)
FEATURES = ('components', 'score', 'forecast', 'reversal', 'risk_score', 'risk_penalty',
            'filters', 'signal_eligible', 'signal', 'trade_warning', 'market_alerts',
            'last_closed_price', 'research_features')


class Archive:
    """Reuse query methods without opening the live archive for writing."""
    bars = Store.bars
    ranges = Store.ranges
    def __init__(self, db):
        self.db = db


def observations(db, start, end):
    """Only remotely acknowledged production snapshots, not replay or PR artifacts."""
    for t, market, payload, stamp, source, reference in db.execute(
        'SELECT s.as_of,s.market,s.payload,p.published_at,p.source,p.reference '
        'FROM scores s JOIN publications p ON s.as_of=p.as_of '
        'WHERE s.as_of>=? AND s.as_of<? ORDER BY s.market,s.as_of', (start, end)):
        if source != 'git_push':
            continue
        row = json.loads(payload)
        published = utc(stamp).timestamp()
        available = utc(row['available_at_utc']).timestamp()
        if not (market.startswith('KRW-') and market == row['market'] and
                t <= available <= published and reference):
            raise ValueError(f'Invalid publication chronology or provenance: {market} {t}')
        if published >= end:
            continue
        features = {key: row.get(key) for key in FEATURES}
        features['research_features'] = decode(features['research_features'])
        yield t, market, published, available, reference, features


def build(source, destination, start, end):
    """Build a disposable SQLite research dataset; input is never changed."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError('Research destination must differ from source')
    if not source.is_file() or start >= end or end % HOUR:
        raise ValueError('Existing source and hour-aligned end required')
    if end > datetime.now(UTC).timestamp():
        raise ValueError('Future evaluation cutoff')
    if any(Path(str(destination) + x).exists() for x in ('-wal', '-shm', '-journal')):
        raise ValueError('Close destination database first')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / 'dataset.sqlite3'
        with closing(read_only(source)) as src, closing(sqlite3.connect(path)) as db:
            src.execute('BEGIN')  # consistent read snapshot across all source tables
            summary = populate(src, db, start, end)
            db.commit()
            if db.execute('PRAGMA integrity_check').fetchone() != ('ok',):
                raise ValueError('Dataset integrity failure')
        path.replace(destination)
    return summary


def populate(src, db, start, end):
    db.executescript("""
        CREATE TABLE observations (
          market TEXT, as_of INTEGER, published REAL, available REAL, reference TEXT,
          features TEXT NOT NULL, PRIMARY KEY(market,as_of));
        CREATE TABLE labels (
          market TEXT, as_of INTEGER, target TEXT, status TEXT NOT NULL,
          entry INTEGER, exit INTEGER, net_return REAL,
          PRIMARY KEY(market,as_of,target));
        CREATE TABLE events (
          market TEXT, target TEXT, event_id INTEGER, first_entry INTEGER,
          first_hit_end INTEGER, last_hit_end INTEGER, positive_windows INTEGER,
          PRIMARY KEY(market,target,event_id));
        CREATE TABLE event_leads (
          market TEXT,target TEXT,event_id INTEGER,lead_hours INTEGER,
          observation_as_of INTEGER, actual_lead_seconds REAL,
          PRIMARY KEY(market,target,event_id,lead_hours));
        CREATE TABLE metadata (key TEXT PRIMARY KEY,value TEXT NOT NULL);
    """)
    groups = defaultdict(list)
    counts = Counter()
    for t, market, pub, available, ref, f in observations(src, start, end):
        groups[market].append((t, pub, f))
        db.execute('INSERT INTO observations VALUES (?,?,?,?,?,?)',
                   (market,t,pub,available,ref,json.dumps(f,allow_nan=False)))
    for market, rows in groups.items():
        # Labels are computed from subsequently observed candles, never from features.
        # Include the full parent hour of every possible entry for reconciliation.
        archive = Archive(src)
        left = start // HOUR * HOUR
        bars = archived_label_bars(archive, market, left, end)
        # The existing replay helper rejects mismatches only when both ranges
        # are known. Here additionally require proven parent and child coverage.
        parents = {b.t for b in archive.bars(market, 'h1', left, end)}
        ranges = [archive.ranges(market, frame) for frame in ('h1', 'm15')]
        verified = {h for h in parents if all(any(a <= h and h + HOUR <= b for a,b in rr) for rr in ranges)}
        bars = {t:b for t,b in bars.items() if t // HOUR * HOUR in verified}
        timeline = sorted((pub,t) for t,pub,_ in rows)
        stamps = [pub for pub,_ in timeline]
        positives = defaultdict(list)
        for t, pub, f in rows:
            signal = Signal(t, market, {}, False, first_open_after(pub), published_at=pub)
            for key, (hours, threshold) in TARGETS.items():
                result = None
                if pub + hours * HOUR > end:
                    status = 'pending'
                else:
                    result = outcome(bars, signal, hours, threshold)
                    status = 'unknown' if result is None else 'positive' if result.hit else 'negative'
                counts[(key,status)] += 1
                db.execute('INSERT INTO labels VALUES (?,?,?,?,?,?,?)',
                           (market,t,key,status,signal.entry,
                            result.exit if result else None,result.net_return if result else None))
                if result is not None and result.hit and threshold is not None:
                    positives[key].append((signal.entry,result.exit))
        # Conservative clustering: overlapping entry-to-hit intervals count as one
        # observed episode. It is not a claim to know the actual surge onset.
        for key, windows in positives.items():
            for event_id, (entry, first_hit, last_hit, n) in enumerate(cluster(windows), 1):
                db.execute('INSERT INTO events VALUES (?,?,?,?,?,?,?)',
                           (market,key,event_id,entry,first_hit,last_hit,n))
                for hours in LEADS:
                    # Hit time is known only within a 15-min candle. Anchor at its
                    # opening, ensuring the requested minimum lead is not overstated.
                    anchor = first_hit - STEP
                    cutoff = anchor - hours * HOUR
                    i = bisect_right(stamps, cutoff) - 1
                    latest = timeline[i] if i >= 0 and stamps[i] > cutoff-HOUR else None
                    db.execute('INSERT INTO event_leads VALUES (?,?,?,?,?,?)',
                               (market,key,event_id,hours,latest[1] if latest else None,
                                anchor-latest[0] if latest else None))
    n = sum(map(len,groups.values()))
    summary = {'schema_version': VERSION, 'mode':'research_only_confirmed_git_push',
               'start':start,'end':end,'markets':len(groups),'observations':n,
               'status':'research_data' if n else 'insufficient_data',
               'labels':{k:{s:counts[k,s] for s in ('positive','negative','unknown','pending')} for k in TARGETS},
               'event_count':db.execute('SELECT count(*) FROM events').fetchone()[0],
               'event_definition':'Overlapping entry-to-first-hit intervals, per market and target; not actual onset',
               'lead_definition':'Last publication within one hour before requested lead cutoff; relative to first hit candle open',
               'limitations':['Only confirmed archived production snapshots, including ineligible markets and EUL.',
                              'Missing outcomes are not negative; no replay, historical raw feature reconstruction or probabilities. Compact raw features are available only after deployment.',
                              'Targets overlap; split by time with embargo before training. Event counts are not independent across targets.',
                              'Event anchors are retrospective descriptions, not tradable signals.']}
    db.executemany('INSERT INTO metadata VALUES (?,?)',
                   ((k,json.dumps(v,allow_nan=False)) for k,v in summary.items()))
    return summary


def cluster(windows):
    merged = []
    for entry, hit in sorted(windows):
        if merged and entry < merged[-1][2]:
            a,b,c,n = merged[-1]
            merged[-1] = (a,min(b,hit),max(c,hit),n+1)
        else:
            merged.append((entry,hit,hit,1))
    return merged


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=Path('.surge-state/history.sqlite3'))
    p.add_argument('--destination',type=Path,default=Path('research/event_dataset.sqlite3'))
    p.add_argument('--days',type=int,choices=range(1,366),default=90)
    p.add_argument('--end',type=utc,help='UTC evaluation cutoff; rounded down to completed hour')
    args=p.parse_args()
    end=math.floor((args.end or datetime.now(UTC)).timestamp()/HOUR)*HOUR
    print(json.dumps(build(args.source,args.destination,end-args.days*DAY,end),indent=2))


if __name__ == '__main__':
    main()
