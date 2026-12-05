"""Read the 4h/+5% holdout evidence without authorizing trading."""

import math

TARGET = '4h_5pct'


def _mapping(obj):
    return obj if isinstance(obj, dict) else {}


def _metrics(data):
    data = _mapping(data)
    out = {}
    for key in ('true_positives', 'false_positives', 'labelled_signals', 'unlabelled_signals'):
        value = data.get(key)
        out[key] = value if type(value) is int and value >= 0 else None
    for key in ('precision', 'recall', 'mean_net_return', 'mean_lead_minutes_upper_bound'):
        value = data.get(key)
        out[key] = value if type(value) in (float, int) and math.isfinite(value) else None
    return out


def review(summary):
    archived = _mapping(_mapping(summary).get('archived'))
    holdout = _mapping(_mapping(archived.get('splits')).get('holdout'))
    target = _mapping(_mapping(holdout.get('targets')).get(TARGET))
    compare = _mapping(target.get('forecast_comparison'))
    ranks = _mapping(compare.get('rankings'))
    objective = _metrics(ranks.get('objective_rank'))
    alerts = _metrics(_mapping(target.get('baseline')).get('threshold_alerts'))
    reasons = []
    if archived.get('mode') != 'archived' or archived.get('status') != 'point_in_time' or not target:
        reasons.append('insufficient_or_unverified_archived_evidence')
    sources = _mapping(archived.get('publication_sources'))
    if not (type(sources.get('git_push')) is int and sources['git_push'] > 0) or set(sources) != {'git_push'}:
        reasons.append('not_production_only')
    net = objective['mean_net_return']
    if net is None or net <= 0:
        reasons.append('positive_cost_adjusted_return_not_shown')
    interval = compare.get('precision_delta_95pct_day_bootstrap')
    if (not isinstance(interval, (list, tuple)) or len(interval) != 2
            or any(type(x) not in (int, float) or not math.isfinite(x) for x in interval)
            or not 0 < interval[0] <= interval[1]):
        reasons.append('superiority_over_baseline_not_shown')
    # This archived summary is not a pre-registered, matched forward-trading
    # test, and may span scoring revisions. It never grants live approval.
    reasons.append('same_revision_forward_validation_required')
    return {
        'status': 'research_only', 'real_money_ready': False, 'target': TARGET,
        'evidence_as_of_utc': archived.get('end_utc'),
        'archived_status': archived.get('status'),
        'holdout_observed_hours': archived.get('holdout_observed_hours'),
        'objective_top3': objective, 'threshold_alerts': alerts, 'reasons': reasons,
    }
