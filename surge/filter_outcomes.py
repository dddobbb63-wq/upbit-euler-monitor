"""Summarize observed filter outcomes without treating missing outcomes as failures."""
from collections import Counter, defaultdict

STATES=('positive','negative','unknown')
MIN_DAYS=10
MIN_KNOWN=30
MIN_COVERAGE=.95


STAGES=('excluded_before_ranking','ranked_not_selected','selected_by_any')


def recall_bounds(selected, other):
    """Sharp bounds conditional on at least one positive, without imputing labels."""
    sp,su=selected.get('positive',0),selected.get('unknown',0)
    op,ou=other.get('positive',0),other.get('unknown',0)
    if sp+su+op+ou==0:
        return None
    low_den=sp+op+ou
    high_den=sp+op+su
    return [sp/low_den if low_den else 1.0,
            (sp+su)/high_den if high_den else 0.0]


def stage_diagnostics(stages):
    """Observation-level retention and union selection, not per-model recall."""
    if set(stages)-set(STAGES):
        raise ValueError('Unknown failure stage')
    counts={k:Counter({s:stages.get(k,{}).get(s,0) for s in STATES}) for k in STAGES}
    excluded,ranked,selected=(counts[k] for k in STAGES)
    total=excluded+ranked+selected
    known=total['positive']
    return {'known_positive_count':known,
            'known_positive_excluded_before_ranking':excluded['positive'],
            'known_positive_excluded_fraction':excluded['positive']/known if known else None,
            'ranking_retention_bounds':recall_bounds(ranked+selected,excluded),
            'union_selection_recall_bounds':recall_bounds(selected,excluded+ranked),
            'unknown_labels_by_stage':{k:v['unknown'] for k,v in counts.items()},
            'unknown_label_priority':sorted((k for k in STAGES if counts[k]['unknown']),
                                            key=lambda k:(-counts[k]['unknown'],k)),
            'promotion_allowed':False,
            'limitations':['Observation-level bounds conditional on at least one positive.',
                           'Union of model selections is not a single model or equal-budget recall.']}


def rates(counts,days):
    if any(type(counts.get(k,0)) is not int or counts.get(k,0)<0 for k in STATES):
        raise ValueError('Invalid label counts')
    p,n,u=(counts.get(k,0) for k in STATES)
    known=p+n;total=known+u
    coverage=known/total if total else None
    return {'positive':p,'negative':n,'unknown':u,'total':total,
            'known_event_rate':p/known if known else None,
            'event_rate_bounds':[p/total,(p+u)/total] if total else None,
            'label_coverage':coverage,'observed_days':days,
            'sample_gate':'exploratory' if days>=MIN_DAYS and known>=MIN_KNOWN
            and coverage is not None and coverage>=MIN_COVERAGE else 'insufficient',
            'promotion_allowed':False}


def aggregate(cohorts):
    groups={};seen=set();times=set();days=defaultdict(set)
    for c in cohorts:
        key=c['artifact_id'];t=c['as_of']
        if key in seen or t in times:raise ValueError('Duplicate cohort')
        seen.add(key);times.add(t)
        day=int(c['published_at']//86400)
        universe=c['counts']
        total=sum(universe.get(k,0) for k in STATES)
        stages=c['failure_stages']
        if set(stages)-set(STAGES):raise ValueError('Unknown failure stage')
        rates(universe,1)
        if any(sum(v.get(s,0) for v in stages.values())!=universe.get(s,0) for s in STATES):
            raise ValueError('Failure stage totals do not reconcile')
        fields={'stage':stages,'filter':c['filter_outcomes'],
                'exclusion':c['exclusion_outcomes'],
                'expansion':c.get('candidate_expansion',{}).get('status_outcomes',{})}
        for family,values in fields.items():
            for name,counts in values.items():
                if any(counts.get(s,0)>universe.get(s,0) for s in STATES):
                    raise ValueError('Group exceeds universe')
                rates(counts,1)
                group=(family,name)
                groups.setdefault(group,Counter()).update({s:counts.get(s,0) for s in STATES})
                if sum(counts.get(s,0) for s in STATES):days[group].add(day)
    result={}
    for (family,name),counts in sorted(groups.items()):
        result.setdefault(family,{})[name]=rates(counts,len(days[(family,name)]))
    return {'mode':'filter_outcome_research_only','cohorts':len(seen),'groups':result,
            'stage_diagnostics':stage_diagnostics({k:groups.get(('stage',k),{}) for k in STAGES}),
            'limitations':['Overlapping market-hour observations, not independent events.',
                           'Filter groups overlap; stage and expansion categories are separate.',
                           'Known-only rates may be selection biased; bounds retain unknowns.',
                           'No eligibility relaxation, threshold fitting or promotion.']}
