"""Non-overlapping cohort diagnostics; input grades must already be authenticated."""
from surge.realtime_rotation import HORIZON,metrics
from surge.evaluation_core import next_open
from surge.cross_venue import STEP
from surge.integrated_shadow import digest
from collections import Counter
from math import isfinite,fsum

COMPARISONS=(('joint_vs_flow','flow','joint'),('combined_vs_joint','joint','combined'),
             ('signed_vs_joint','joint','signed_binance_joint'))

def compare(pairs,base,candidate):
    # Use identical market/cohort support, then assess the effect of filtering.
    baseline=Counter();retained=Counter();removed=Counter();returns=[]
    support=0;cohorts=0;days=set();first=last=None;missing_returns=0
    all_baseline=0;missing_candidate=Counter()
    for x in pairs:
        pub=x['grade']['publication'];rows=x['prediction']['rows'];out=x['grade']['outcomes']
        all_baseline+=sum(r.get(base) is True for r in rows.values())
        for m,r in rows.items():
            if r.get(base) is True and type(r.get(candidate)) is not bool:
                missing_candidate[out[m]['status']]+=1
        eligible=[m for m,r in rows.items() if type(r.get(base)) is bool and type(r.get(candidate)) is bool]
        if not eligible:continue
        support+=len(eligible)
        if any(rows[m][candidate] and not rows[m][base] for m in eligible):
            raise ValueError('Candidate is not a nested filter')
        if not any(rows[m][base] for m in eligible):continue
        cohorts+=1;days.add(int(pub//86400));first=pub if first is None else first;last=pub
        for m in eligible:
            a,b=rows[m][base],rows[m][candidate]
            if b and not a:raise ValueError('Candidate is not a nested filter')
            if not a:continue
            o=out[m];status=o['status'];baseline[status]+=1
            (retained if b else removed)[status]+=1
            if b and status!='unknown':
                r=o.get('net_return')
                if type(r) in (int,float) and isfinite(r):returns.append(r)
                else:missing_returns+=1
    def measure(c):
        n=sum(c.values());p=c['positive'];u=c['unknown'];resolved=n-u
        return {'n':n,'positive':p,'negative':c['negative'],'unknown':u,
                'coverage':resolved/n if n else None,
                'precision_bounds':[p/n,(p+u)/n] if n else None}
    a,b,c=map(measure,(baseline,retained,removed))
    denom=b['positive']+c['positive']+c['unknown']
    retention=b['positive']/denom if denom else None
    span=(last-first)/86400 if first is not None else 0
    mean=fsum(returns)/len(returns) if returns else None
    matched_fraction=a['n']/all_baseline if all_baseline else None
    full_denom=denom+missing_candidate['positive']+missing_candidate['unknown']
    full_retention=b['positive']/full_denom if full_denom else None
    checks={'span_30d':span>=30,'at_least_20_distinct_days':len(days)>=20,
            'at_least_300_resolved_candidate':b['positive']+b['negative']>=300,
            'outcome_coverage_95pct':(a['coverage'] or 0)>=.95 and (b['coverage'] or 0)>=.95,
            'conservative_precision_improvement':bool(a['n'] and b['n'] and b['precision_bounds'][0]>a['precision_bounds'][1]),
            'conservative_hit_retention_80pct':retention is not None and retention>=.80,
            'baseline_signal_support_80pct':matched_fraction is not None and matched_fraction>=.80,
            'full_baseline_hit_retention_80pct':full_retention is not None and full_retention>=.80,
            'positive_resolved_mean_net_return':mean is not None and mean>0 and missing_returns==0}
    return {'common_support':support,'support_cohorts':cohorts,'distinct_days':len(days),'span_days':span,
            'baseline':a,'candidate':b,'removed':c,'conservative_hit_retention':retention,
            'resolved_mean_net_return':mean,'missing_resolved_returns':missing_returns,
            'all_baseline_signals':all_baseline,'baseline_signal_support_fraction':matched_fraction,
            'missing_candidate_outcomes':dict(missing_candidate),'full_baseline_conservative_hit_retention':full_retention,
            'checks':checks,'research_gate_met':all(checks.values()),'promotion_allowed':False}

def aggregate(pairs):
    ordered=sorted(pairs,key=lambda x:(x['grade']['publication'],x['artifact_id']))
    seen=set();accepted=[];excluded=[];last_end=0
    for x in ordered:
        p=x['prediction'];g=x['grade'];pub=g['publication'];entry=next_open(pub,STEP)
        if x['artifact_id'] in seen:raise ValueError('Duplicate artifact')
        seen.add(x['artifact_id'])
        if g['prediction_sha256']!=digest(p) or g['entry']!=entry or g['end']!=entry+HORIZON or g['metrics']!=metrics(p,g['outcomes'],pub):
            raise ValueError('Grade reproduction mismatch')
        if entry<last_end:excluded.append(x['artifact_id']);continue
        accepted.append(x);last_end=g['end']
    totals={}
    modes={x['prediction'].get('mode','legacy') for x in accepted}
    if len(modes)>1:raise ValueError('Mixed prediction policies')
    for key in ('matched_flow','matched_joint','matched_joint_external','matched_combined','matched_joint_signed','matched_signed_binance'):
        c={k:sum(x['grade']['metrics'][key][k] for x in accepted) for k in ('n','positive','negative','unknown')}
        n=c['n'];resolved=c['positive']+c['negative']
        totals[key]={**c,'coverage':resolved/n if n else None,'precision_bounds':[c['positive']/n,(c['positive']+c['unknown'])/n] if n else None}
    span=(accepted[-1]['grade']['publication']-accepted[0]['grade']['publication'])/86400 if len(accepted)>1 else 0
    base=totals['matched_flow'];joint=totals['matched_joint']
    enough=span>=30 and joint['positive']+joint['negative']>=300 and (joint['coverage'] or 0)>=.95 and (base['coverage'] or 0)>=.95
    advantage=bool(enough and joint['precision_bounds'][0]>base['precision_bounds'][1])
    universe=sum(len(x['prediction']['rows']) for x in accepted)
    known=sum(sum(r.get('flow') is not None for r in x['prediction']['rows'].values()) for x in accepted)
    # Count hit and miss by explicit signal status; unknown is not a true negative.
    misses={}
    for x in accepted:
        for reason in x['grade']['metrics']['miss_attribution'].values():misses[reason]=misses.get(reason,0)+1
    lane_misses={}
    for x in accepted:
        for lane,counts in x['grade']['metrics']['lane_miss_attribution'].items():
            lane_misses.setdefault(lane,Counter()).update(counts)
    return {'lane_miss_attribution_counts':{k:dict(v) for k,v in lane_misses.items()},
            'comparisons':{name:compare(accepted,base,candidate) for name,base,candidate in COMPARISONS},
            'miss_attribution_counts':misses,'universe_market_cohorts':universe,'known_flow_market_cohorts':known,
            'flow_observation_fraction':known/universe if universe else None,'accepted':len(accepted),'overlap_excluded':excluded,'span_days':span,'totals':totals,
            'sample_gate_met':enough,'conservative_precision_advantage':advantage,
            'promotion_allowed':False,'limitations':['Input authentication is external to this pure aggregation.',
                'Non-overlap reduces temporal duplication but does not prove independence.',
                'Cost-model return is not an actual fill; thresholds are research proposals, not statistical significance or a promotion gate.']}
