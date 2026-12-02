"""Summarize observed filter outcomes without treating missing outcomes as failures."""
from collections import Counter, defaultdict

STATES=('positive','negative','unknown')
MIN_DAYS=10
MIN_KNOWN=30
MIN_COVERAGE=.95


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
            'limitations':['Overlapping market-hour observations, not independent events.',
                           'Filter groups overlap; stage and expansion categories are separate.',
                           'Known-only rates may be selection biased; bounds retain unknowns.',
                           'No eligibility relaxation, threshold fitting or promotion.']}
