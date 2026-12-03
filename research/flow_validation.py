"""Fixed diagnostics for incremental usefulness of the buy-flow ranker."""
from collections import Counter, defaultdict
from math import isfinite

BASE, FLOW = 'domestic_common', 'flow_common'
MIN_CHANGED_DAYS = 10
MIN_CHANGED = 30
MIN_VERIFIED_POOL_LABEL_COVERAGE = .95
MIN_POSITIVE_DAYS = 3


def number(value):
    return type(value) in (int,float) and isfinite(value)


def lower_positive(interval):
    return (isinstance(interval,(list,tuple)) and len(interval)==2
            and all(number(v) for v in interval) and 0<interval[0]<=interval[1])


def validate_model(rows, comparison):
    """Take only pairs that already passed the authenticated comparison schema."""
    daily = defaultdict(Counter)
    total_known=total_pool=0
    for r in rows:
        if len(r['verified_pool'])<2:
            continue
        k=int(r['publication']//86400)
        d=daily[k]
        a,b=(r['rankings'][m][0] for m in (BASE,FLOW))
        d['comparable']+=1
        known=sum(x['status']!='unknown' for x in r['outcomes'].values())
        total_known+=known
        total_pool+=len(r['outcomes'])
        if a==b:
            d['unchanged']+=1
            continue
        d['changed']+=1
        x,y=r['outcomes'][a],r['outcomes'][b]
        if 'unknown' in (x['status'],y['status']):
            d['unknown_changed']+=1
            continue
        d['complete_changed']+=1
        dh=int(y['status']=='positive')-int(x['status']=='positive')
        dr=y['net_return']-x['net_return']
        d['hit_delta']+=dh
        d['net_return_delta_sum']+=dr
    changed_days=[d for d in daily.values() if d['complete_changed']]
    changed=sum(d['complete_changed'] for d in changed_days)
    hit_sum=sum(d['hit_delta'] for d in changed_days)
    return_sum=sum(d['net_return_delta_sum'] for d in changed_days)
    unknown=sum(d['unknown_changed'] for d in daily.values())
    coverage=total_known/total_pool if total_pool else None
    miss_base=comparison['arms'][BASE]['known_missed_in_verified_pool']
    miss_flow=comparison['arms'][FLOW]['known_missed_in_verified_pool']
    reasons = []
    if changed < MIN_CHANGED:
        reasons.append('too_few_completed_changed_pairs')
    if len(changed_days)<MIN_CHANGED_DAYS:
        reasons.append('too_few_days_with_changed_picks')
    if unknown:
        reasons.append('changed_pairs_with_unknown_outcomes')
    if coverage is None or coverage<MIN_VERIFIED_POOL_LABEL_COVERAGE:
        reasons.append('inadequate_verified_pool_label_coverage')
    if comparison['evidence_status']!='exploratory_comparison':
        reasons.append('paired_report_evidence_insufficient')
    readiness='insufficient_sample'
    if not reasons:
        readiness='no_robust_improvement'
        if not lower_positive(comparison['precision_delta_interval']):
            reasons.append('precision_lift_not_distinguishable_from_zero')
        if not lower_positive(comparison['net_return_delta_interval']):
            reasons.append('net_lift_not_distinguishable_from_zero')
        flow_return=comparison['arms'][FLOW]['mean_net_return']
        if not number(flow_return) or flow_return<=0:
            reasons.append('flow_model_net_return_not_positive')
        if miss_flow>miss_base:
            reasons.append('more_missed_surges_in_verified_pool')
        positives=sum(d['hit_delta']>0 and d['net_return_delta_sum']>0 for d in changed_days)
        if positives<MIN_POSITIVE_DAYS or any(hit_sum-d['hit_delta']<=0 or
                return_sum-d['net_return_delta_sum']<=0 for d in changed_days):
            reasons.append('not_robust_to_removing_one_day')
        if not reasons:
            readiness='candidate_for_prospective_paper_holdout'
    return {'mode':'fixed_buy_flow_validation_v1','status':readiness,'reasons':reasons,
            'completed_changed_pairs':changed,'distinct_completed_changed_days':len(changed_days),
            'unknown_changed_pairs':unknown,'verified_pool_label_coverage':coverage,
            'changed_pair_hit_delta':hit_sum/changed if changed else None,
            'changed_pair_mean_net_return_delta':return_sum/changed if changed else None,
            'missed_delta_in_verified_pool':miss_flow-miss_base,
            'by_publication_day_utc':dict(daily),'promotion_allowed':False,
            'limitation':'The overlapping rolling window is diagnostic; passing only permits a new paper holdout.'}
