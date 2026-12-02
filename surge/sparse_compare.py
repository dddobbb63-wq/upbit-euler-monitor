"""Paired prospective comparison on identical published cohorts."""
from collections import defaultdict
from statistics import mean
from surge.backtest import Signal, first_open_after, outcome, archived_label_bars
from surge.market import utc

def compare(store, cohorts, evaluated_at, k=3):
    """Cohorts must contain archived baseline and research rows, never reconstructed alerts."""
    counts = defaultdict(list)
    seen = set()
    for cohort in cohorts:
        published = utc(cohort['available_at_utc']).timestamp()
        cutoff = int(utc(cohort['as_of_utc']).timestamp())
        if published < cutoff or published+14400 > evaluated_at:
            continue
        if cutoff in seen:
            raise ValueError('duplicate cohort')
        seen.add(cutoff)
        rows = cohort['rows']
        if len({r['market'] for r in rows}) != len(rows):
            raise ValueError('duplicate market')
        results = {}
        entry = first_open_after(published)
        for row in rows:
            market = row['market']
            signal = Signal(cutoff,market,{},True,entry,published_at=published)
            labels = archived_label_bars(store,market,entry//3600*3600,signal.end_of_horizon(4)+3600)
            results[market] = outcome(labels,signal,4,.05)
        for model in ('baseline','reversal','burst'):
            eligible = [r for r in rows if r.get(model) is not None]
            selected = sorted(eligible,key=lambda r:(-r[model],r['market']))[:k]
            counts[model].append((list(results.values()),[results[r['market']] for r in selected]))
    report = {}
    for model, groups in counts.items():
        universe = [v for all_rows,_ in groups for v in all_rows if v is not None]
        picks = [v for _,selected in groups for v in selected]
        known = [v for v in picks if v is not None]
        tp = sum(v.hit for v in known)
        positives = sum(v.hit for v in universe)
        negatives = len(universe)-positives
        report[model] = {'cohorts':len(groups),'issued':len(picks),'labelled':len(known),
                         'unlabelled':len(picks)-len(known),'precision':tp/len(known) if known else None,
                         'recall':tp/positives if positives else None,
                         'false_positive_rate':(len(known)-tp)/negatives if negatives else None,
                         'mean_net_return':mean(v.net_return for v in known) if known else None}
    return {'status':'research_only','mature_cohorts':len(seen),'models':report}
