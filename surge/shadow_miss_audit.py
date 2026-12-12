"""Bounded point-in-time universe review, research only; no fitting on outcomes."""
from collections import Counter
from surge.backtest import HOUR,STEP,TARGETS,Signal,first_open_after,archived_label_bars,outcome
from surge.shadow_quality import phase,dormant_watch
from surge.candidate_expansion import select_before_labels,evaluate as evaluate_expansion
from surge.frozen_hypothesis_comparison import plan as hypothesis_plan,evaluate as hypothesis_evaluate

from surge.setup_trigger_risk import plan as str_plan,evaluate as str_evaluate

def review(archive,report,receipt,source,cutoff):
    pub=receipt['published_at'];hours,target=TARGETS[report['target']]
    if pub+hours*HOUR>cutoff:return None
    if len({r['market'] for r in source})!=len(source):raise ValueError('Duplicate source market')
    from surge.market import utc
    if any(utc(r['as_of_utc']).timestamp()!=report['as_of'] or utc(r['available_at_utc']).timestamp()!=report['available_at'] for r in source):
        raise ValueError('Audit source chronology mismatch')
    entry=first_open_after(pub);end=int((pub+hours*HOUR)//STEP)*STEP
    left=entry//HOUR*HOUR;right=min(cutoff,((end+HOUR-1)//HOUR)*HOUR)
    ranks=report['rankings'];picks={m for v in ranks.values() for m in v}
    scores={r['market']:r for r in report['predictions']}
    expansion=select_before_labels(source,report);all_labels={};net_returns={}
    frozen_plan=hypothesis_plan(source)
    timing_plan=str_plan(source)
    from surge.v3_forward import verify as verify_v3
    v3_forward_verified=verify_v3(source,report)
    counts=Counter();hits=[];selected={};model_hits=Counter();model_unknown=Counter();patterns={};stages={};exclusion_counts={};filter_outcomes={}
    for row in source:
        m=row['market']
        if not m.startswith('KRW-') or m in ('KRW-BTC','KRW-EUL'):continue
        bars=archived_label_bars(archive,m,left,right)
        parents={b.t for b in archive.bars(m,'h1',left,right)}
        ranges=[archive.ranges(m,f) for f in ('h1','m15')]
        bars={k:b for k,b in bars.items() if k//HOUR*HOUR in parents and all(any(a<=k//HOUR*HOUR and k//HOUR*HOUR+HOUR<=z for a,z in rr) for rr in ranges)}
        o=outcome(bars,Signal(report['as_of'],m,{},False,entry,published_at=pub),hours,target)
        state='unknown' if o is None else 'positive' if o.hit else 'negative'
        pattern=dormant_watch(row)
        for family in pattern['families'] if pattern['status']=='dormant_base_watch' else []:
            patterns.setdefault(family,Counter())[state]+=1
        all_labels[m]=state
        if o is not None:net_returns[m]=o.net_return
        counts[state]+=1
        stage='selected_by_any' if m in picks else 'ranked_not_selected' if m in scores else 'excluded_before_ranking'
        stages.setdefault(stage,Counter())[state]+=1
        if stage=='excluded_before_ranking':
            reason=report.get('exclusions',{}).get(m)
            key=reason if isinstance(reason,str) and reason else 'unknown_exclusion'
            exclusion_counts.setdefault(key,Counter())[state]+=1
        for name,status in (row.get('filters') or {}).items():
            filter_outcomes.setdefault(f'{name}:{status}',Counter())[state]+=1
        if m in scores:counts['eligible_'+state]+=1
        if m in picks:selected[m]=state
        for n,v in ranks.items():
            if m in v:
                if state=='positive':model_hits[n]+=1
                elif state=='unknown':model_unknown[n]+=1
        if state=='positive':
            hits.append({'market':m,'picked_by':[n for n,v in ranks.items() if m in v],
                'eligible':m in scores,'exclusion':report.get('exclusions',{}).get(m),
                'baseline':row.get('score'),'model_scores':scores.get(m),'phase':phase(row),'dormant':pattern,'filters':row.get('filters'),'net_return':o.net_return})
    return {'artifact_id':receipt['artifact_id'],'as_of':report['as_of'],'published_at':pub,
        'counts':dict(counts),'pattern_outcomes':{n:dict(v) for n,v in patterns.items()},'actual_hits':hits,'missed_by_all':sum(not h['picked_by'] for h in hits),
        'failure_stages':{n:dict(v) for n,v in stages.items()},
        'exclusion_outcomes':{n:dict(v) for n,v in exclusion_counts.items()},
        'filter_outcomes':{n:dict(v) for n,v in filter_outcomes.items()},
        'candidate_expansion':evaluate_expansion(expansion,all_labels,ranks.get('baseline',[])),
        'hypothesis_comparison':hypothesis_evaluate(frozen_plan,all_labels,net_returns),
        'setup_trigger_risk':str_evaluate(timing_plan,all_labels,net_returns),
        'v3_forward_verified':v3_forward_verified,
        'selected_outcomes':selected,'model_hits':{n:model_hits[n] for n in ranks},
        'model_unknown':{n:model_unknown[n] for n in ranks},
        'limitations':['Universe frozen at original snapshot; missing coverage stays unknown.',
                       'Not market-wide recall where labels are unknown; no retraining or model promotion.',
                       'Filter outcomes overlap and are associations, not causal attribution.']}
