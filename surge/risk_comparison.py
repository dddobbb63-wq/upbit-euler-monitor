"""Paired risk comparison; never optimize or select policies on the holdout."""
from collections import Counter
from statistics import mean
from surge.risk_execution import POLICIES,simulate,stop_plan

def scenarios(bars,decision,history,pattern):
    plan=stop_plan(history,pattern)
    return {p:simulate(bars,decision,p,plan) for p in POLICIES}

def summarize(rows):
    result={}
    for p in POLICIES:
        all_rows=[r[p] for r in rows]
        resolved=[r for r in all_rows if r['status']=='resolved']
        pairs=[(r['no_stop'],r[p]) for r in rows
               if r['no_stop']['status']==r[p]['status']=='resolved']
        wins=sum(r['net_return']>0 for r in resolved)
        result[p]={'signals':len(rows),'resolved':len(resolved),
                   'unknown':sum(r['status']=='unknown' for r in all_rows),
                   'unavailable':sum(r['status']=='unavailable' for r in all_rows),
                   'exit_counts':dict(Counter(r['reason'] for r in resolved)),
                   'profitable_rate':wins/len(resolved) if resolved else None,
                   'target_hits':sum(r['target_hit'] for r in resolved),
                   'mean_net_return':mean(r['net_return'] for r in resolved) if resolved else None,
                   'worst_net_return':min((r['net_return'] for r in resolved),default=None),
                   'paired_count':len(pairs),
                   'paired_baseline_return':mean(a['net_return'] for a,b in pairs) if pairs else None,
                   'paired_policy_return':mean(b['net_return'] for a,b in pairs) if pairs else None,
                   'paired_delta':mean(b['net_return']-a['net_return'] for a,b in pairs) if pairs else None,
                   'paired_improved':sum(b['net_return']>a['net_return'] for a,b in pairs),
                   'paired_worsened':sum(b['net_return']<a['net_return'] for a,b in pairs)}
    common=[r for r in rows if all(r[p]['status']=='resolved' for p in POLICIES)]
    return {'mode':'paired_stop_research_only','policies':result,'all_policy_common_count':len(common),
            'all_policy_common_returns':{p:mean(r[p]['net_return'] for r in common) if common else None for p in POLICIES},
            'promotion_allowed':False,
            'limitations':['Full horizon observed for every scenario; unavailable stops never counted as zero return.',
                           'Same original signal and cooldown for all policies, no reinvestment or overlapping capital model.',
                           'Stop-first ambiguity, gap-open fills and existing constant costs are hypothetical; actual fills unverified.',
                           'Reused dataset is exploratory; no policy selection or independent validation.']}
