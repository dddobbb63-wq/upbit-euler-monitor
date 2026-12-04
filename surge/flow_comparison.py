"""Matched research evaluation of an existing price rank versus verified buy flow."""

import argparse
from collections import Counter, defaultdict
import json
from math import isfinite
from pathlib import Path
from statistics import mean

from surge.paired_evaluation import bootstrap, MIN_DAYS, MIN_COVERAGE
from surge.integrated_shadow import MAX_MARKET_AGE

CORE = ('domestic_common', 'flow_common')
MODE = 'verified_buy_flow_paired_v1'
MIN_CHANGED = 30


def evaluate_intent(pred, publication, now, assessor=None):
    if assessor is None:
        from surge.altcoin_prospective import assess
        assessor = assess
    verified = [r['asset'] for r in pred['rows'] if r['flow_bonus'] is not None]
    if len(verified) != len(set(verified)):
        raise ValueError('Duplicate verified asset')
    ranks = {k: pred['rankings'][k] for k in CORE}
    raw = assessor(dict(pred, rankings={**ranks, 'verified_pool': verified}),
                   publication, now, market_for=lambda m: m)
    return {
        'mode': MODE, 'cutoff': pred['cutoff'], 'publication': publication,
        'source_sha256': pred['source_sha256'], 'candidate_pool_size': len(pred['rows']),
        'verified_pool': verified, 'rankings': ranks, 'outcomes': raw['outcomes'],
        'promotion_allowed': False,
    }


def compare(records):
    by_day = defaultdict(lambda: [0., 0., 0])
    counts = {k: Counter() for k in CORE}
    missed = Counter()
    total = Counter()
    returns = {k: [] for k in CORE}
    known_paired_returns = []
    seen_cutoffs = set()
    seen_receipts = set()
    for r in records:
        if r.get('mode') != MODE:
            raise ValueError('Unexpected evaluation mode')
        cutoff, pub = r['cutoff'], r['publication']
        receipt = r['receipt']
        artifact_id = receipt['artifact_id']
        if not (type(cutoff) is int and cutoff % 300 == 0 and type(pub) in (int,float)
                and isfinite(pub) and cutoff <= pub <= cutoff + MAX_MARKET_AGE and receipt['published_at'] == pub
                and type(artifact_id) is int and artifact_id > 0):
            raise ValueError('Invalid publication evidence')
        if cutoff in seen_cutoffs or artifact_id in seen_receipts:
            raise ValueError('Duplicate cohort or receipt')
        seen_cutoffs.add(cutoff)
        seen_receipts.add(artifact_id)
        assets, ranks, outcomes = r['verified_pool'], r['rankings'], r['outcomes']
        pool = set(assets)
        if (len(pool) != len(assets) or set(ranks) != set(CORE) or set(outcomes) != pool
                or not 0 <= len(pool) <= r['candidate_pool_size'] <= 4
                or any(len(v) != min(1, len(pool)) or not set(v) <= pool for v in ranks.values())):
            raise ValueError('Invalid matched coverage')
        for o in outcomes.values():
            if (o.get('status') not in ('positive','negative','unknown')
                    or o['status'] != 'unknown' and (type(o.get('net_return')) not in (int,float)
                                                     or not isfinite(o['net_return']))):
                raise ValueError('Invalid outcome')
        total['pool'] += r['candidate_pool_size']
        total['verified'] += len(pool)
        if len(pool) < 2:
            total['noncompetitive'] += 1
            continue
        total['competitive'] += 1
        positive = {m for m in pool if outcomes[m]['status'] == 'positive'}
        total['verified_pool_hits'] += len(positive)
        total['verified_pool_unknown'] += sum(o['status']=='unknown' for o in outcomes.values())
        for k in CORE:
            m = ranks[k][0]
            o = outcomes[m]
            counts[k][o['status']] += 1
            missed[k] += len(positive-{m})
            if o['status'] != 'unknown':
                returns[k].append(o['net_return'])
        a, b = (ranks[k][0] for k in CORE)
        if a == b:
            total['unchanged'] += 1
            total['paired_known_or_cancels'] += 1
            by_day[int(pub//86400)][2] += 1
            continue
        total['changed'] += 1
        base, flow = outcomes[a], outcomes[b]
        if base['status'] == 'unknown' or flow['status'] == 'unknown':
            total['changed_unknown'] += 1
            continue
        total['paired_known_or_cancels'] += 1
        ret_delta = flow['net_return'] - base['net_return']
        known_paired_returns.append(ret_delta)
        d = by_day[int(pub//86400)]
        d[0] += int(flow['status']=='positive') - int(base['status']=='positive')
        d[1] += ret_delta
        d[2] += 1

    paired_n = total['paired_known_or_cancels']
    total_n = total['competitive']
    coverage = paired_n/total_n if total_n else None
    blocks = list(by_day.values())
    # Unknown changed outcomes may alter the apparent advantage: intervals
    # require complete paired labels. Same selections cancel exactly.
    enough = (len(blocks) >= MIN_DAYS and total['changed'] >= MIN_CHANGED
              and coverage == 1 and all(total_n and sum(counts[k][s] for s in ('positive','negative'))/total_n
                                        >= MIN_COVERAGE for k in CORE))
    summaries = {}
    for k,c in counts.items():
        known = c['positive']+c['negative']
        summaries[k] = dict(hits=c['positive'], misses=c['negative'], unknown=c['unknown'],
                            known_precision=c['positive']/known if known else None,
                            known_missed_in_verified_pool=missed[k],
                            mean_net_return=mean(returns[k]) if returns[k] else None)
    return {
        'cohorts':len(records), 'competitive_cohorts':total_n,
        'noncompetitive_cohorts':total['noncompetitive'],
        'rank_changed':total['changed'], 'rank_unchanged': total['unchanged'],
        'unknown_changed':total['changed_unknown'], 'paired_coverage':coverage,
        'candidate_observations':total['pool'], 'verified_flow_observations':total['verified'],
        'mature_days_with_pair_evidence':len(blocks), 'verified_pool_positive':total['verified_pool_hits'],
        'verified_pool_unknown':total['verified_pool_unknown'], 'arms':summaries,
        'precision_delta_paired':sum(d[0] for d in blocks)/paired_n if paired_n else None,
        'net_return_delta_paired':sum(known_paired_returns)/paired_n if paired_n else None,
        'precision_delta_interval':bootstrap([(d[0],0,d[2]) for d in blocks]) if enough else None,
        'net_return_delta_interval':bootstrap([(d[1],0,d[2]) for d in blocks]) if enough else None,
        'evidence_status':'exploratory_comparison' if enough else 'insufficient',
        'promotion_allowed':False,
        'limitations':['Recall counts apply only to each verified-flow candidate pool, not market-wide events.',
                       'Repeated asset/cohort picks are not independent; comparison resamples UTC days.',
                       'Cost-adjusted simulated candle returns are not execution or observed fills.'],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reports', type=Path, nargs='+')
    args = p.parse_args()
    print(json.dumps(compare([json.loads(p.read_text()) for p in args.reports]), allow_nan=False))


if __name__ == '__main__':
    main()
