"""Non-overlapping cohort diagnostics; input grades must already be authenticated."""
from surge.realtime_rotation import HORIZON,metrics
from surge.evaluation_core import next_open
from surge.cross_venue import STEP
from surge.integrated_shadow import digest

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
    return {'miss_attribution_counts':misses,'universe_market_cohorts':universe,'known_flow_market_cohorts':known,
            'flow_observation_fraction':known/universe if universe else None,'accepted':len(accepted),'overlap_excluded':excluded,'span_days':span,'totals':totals,
            'sample_gate_met':enough,'conservative_precision_advantage':advantage,
            'promotion_allowed':False,'limitations':['Input authentication is external to this pure aggregation.',
                'Non-overlap reduces temporal duplication but does not prove independence.',
                'No execution, significance or profitability gate.']}
