"""Retrospective event lead profiles versus contemporaneous eligible markets."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import closing
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import DAY, HOUR, STEP, TARGETS
from surge.event_dataset import LEADS, VERSION
from surge.feature_comparison import NAMES, features

MIN_PEERS = 5
MIN_EVENTS = 100
MIN_DAYS = 30
MIN_COVERAGE = .7
EVENT_TARGETS = tuple(k for k, (_, threshold) in TARGETS.items() if threshold is not None)


def percentile(value, sorted_values):
    """Midrank against other peers; sorted_values includes the case once."""
    if value is None or len(sorted_values) - 1 < MIN_PEERS:
        return None
    left = bisect_left(sorted_values, value)
    right = bisect_right(sorted_values, value)
    if right == left:
        raise ValueError('Case is missing from its reference cohort')
    return (left + .5 * (right - left - 1)) / (len(sorted_values) - 1)


def cohort(rows):
    observations = {}
    peers = defaultdict(lambda: defaultdict(list))
    for t, market, published, available, ref, payload in rows:
        if not (market.startswith('KRW-') and math.isfinite(published) and
                math.isfinite(available) and t <= available <= published and ref):
            raise ValueError('Invalid observation provenance or chronology')
        row = json.loads(payload)
        eligible = market != 'KRW-EUL' and row.get('signal_eligible') is True
        f = features(row) if eligible else None
        key = (published, ref)
        observations[market] = (published, key, f)
        if f is not None:
            for name in NAMES:
                if f[name] is not None:
                    peers[key][name].append(f[name])
    for by_name in peers.values():
        for values in by_name.values():
            values.sort()
    return observations, peers


def summarize(db):
    counts = {(target, h): {'events':0,'snapshot_present':0,'eligible_cases':0}
              for target in EVENT_TARGETS for h in LEADS}
    ranks = defaultdict(lambda: defaultdict(list))
    matched = defaultdict(int)
    leads = db.execute("""
        SELECT l.market,l.target,l.event_id,l.lead_hours,l.observation_as_of,
               l.actual_lead_seconds,e.first_hit_end
        FROM event_leads l LEFT JOIN events e USING(market,target,event_id)
        ORDER BY l.observation_as_of,l.market,l.target,l.event_id,l.lead_hours
    """)
    observation_groups = iter(groupby(db.execute(
        'SELECT as_of,market,published,available,reference,features '
        'FROM observations ORDER BY as_of,market'), key=lambda r:r[0]))
    current = next(observation_groups, None)
    for t, group in groupby(leads, key=lambda r:r[4]):
        cases, peers = {}, {}
        if t is not None:
            while current is not None and current[0] < t:
                current = next(observation_groups, None)
            if current is None or current[0] != t:
                raise ValueError('Lead points to an absent cohort')
            cases, peers = cohort(current[1])
            current = next(observation_groups, None)
        for market,target,event_id,h,_,actual,hit_end in group:
            if target not in EVENT_TARGETS or h not in LEADS or hit_end is None:
                raise ValueError('Invalid event lead identity')
            if market == 'KRW-EUL':
                continue
            c = counts[target,h]
            c['events'] += 1
            if t is None:
                if actual is not None:
                    raise ValueError('Missing snapshot has a lead duration')
                continue
            if market not in cases:
                raise ValueError('Lead points to an absent market')
            published, key, f = cases[market]
            anchor = hit_end - STEP
            computed = anchor - published
            if (actual is None or not math.isfinite(actual) or
                    not math.isclose(actual, computed, rel_tol=0, abs_tol=1e-6) or
                    not h*HOUR <= computed < (h+1)*HOUR):
                raise ValueError('Invalid event lead chronology')
            c['snapshot_present'] += 1
            if f is None:
                continue
            c['eligible_cases'] += 1
            for name in NAMES:
                p = percentile(f[name], peers[key].get(name, []))
                if p is not None:
                    k = (target,h,name)
                    matched[k] += 1
                    ranks[k][anchor//DAY].append(p)
    targets = {}
    for target in EVENT_TARGETS:
        targets[target] = {}
        for h in LEADS:
            c = counts[target,h]
            metrics = {}
            for name in NAMES:
                k = (target,h,name)
                n = matched[k]
                days = ranks.get(k,{})
                coverage = n/c['eligible_cases'] if c['eligible_cases'] else None
                ready = (n >= MIN_EVENTS and len(days) >= MIN_DAYS and
                         coverage is not None and coverage >= MIN_COVERAGE)
                metrics[name] = {'matched_events':n,'event_days':len(days),
                    'eligible_case_coverage':coverage,
                    'status':'descriptive_only' if ready else 'insufficient_data',
                    'mean_daily_median_percentile':mean(median(v) for v in days.values()) if ready else None}
            targets[target][str(h)] = {'counts':c,'features':metrics}
    return targets


def report(source):
    source = Path(source)
    if not source.is_file():
        raise ValueError('Dataset missing')
    with closing(read_only(source)) as db:
        db.execute('BEGIN')
        meta = {k:json.loads(v) for k,v in db.execute('SELECT key,value FROM metadata')}
        if meta.get('schema_version') != VERSION or meta.get('mode') != 'research_only_confirmed_git_push':
            raise ValueError('Unexpected dataset version or source')
        targets = summarize(db)
    ready = any(f['status']=='descriptive_only' for t in targets.values()
                for h in t.values() for f in h['features'].values())
    return {'schema_version':1,'mode':'retrospective_event_lead_profile',
            'status':'descriptive_only' if ready else 'insufficient_data',
            'source_start':meta['start'],'source_end':meta['end'],
            'gates':{'minimum_other_peers':MIN_PEERS,'minimum_events':MIN_EVENTS,
                     'minimum_event_days':MIN_DAYS,'minimum_eligible_case_coverage':MIN_COVERAGE},
            'targets':targets,
            'limitations':['Anchor is the opening of the first target-hit candle, not actual surge onset.',
                'Eligible peers share the exact confirmed publication time and reference; case excluded, ties half-weighted.',
                'Peers may themselves surge later; this is not a negative control or a forecast.',
                'A percentile of 0.5 is the middle of the peer distribution, not a 50% surge probability.',
                'Missing lead snapshots and ineligible cases are counted separately; no backfill.',
                'Days equally weighted; overlapping events and targets are dependent.',
                'Sample gates are descriptive guards, not statistical significance; no live ranking changes.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('research/event_dataset.sqlite3'))
    p.add_argument('--output',type=Path,default=Path('research/lead_profile.json'))
    args=p.parse_args()
    if args.dataset.resolve()==args.output.resolve():
        p.error('Output must differ from dataset')
    result=report(args.dataset)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temp:
        path=Path(temp)/'profile.json'
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        path.replace(args.output)
    print(json.dumps({'status':result['status'],'targets':list(result['targets'])}))


if __name__=='__main__':
    main()
