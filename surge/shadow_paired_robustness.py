"""Paired outcome diagnostics on authenticated, matured shadow receipts.

Day blocks are sensitivity summaries, not independent observations or p-values.
No training, model selection, or production promotion is performed.
"""
from collections import defaultdict
from surge.shadow_receipts import NAMES, finite
from surge.backtest import K

STATES=('positive','negative','unknown','pending')
MIN_DAYS=10
MIN_PICKS=30
MIN_LABEL_COVERAGE=.95

def summarize(rows):
    n=sum(r['n'] for r in rows)
    lo=sum(r['lo'] for r in rows)
    hi=sum(r['hi'] for r in rows)
    nr=sum(r['return_n'] for r in rows)
    return {'picks_per_arm':n,'changed_picks_per_arm':sum(r['changed'] for r in rows),
            'paired_precision_delta_bounds':[lo/n,hi/n] if n else None,
            'paired_return_support':nr/n if n else None,
            'paired_mean_modeled_net_return_delta':sum(r['return_delta'] for r in rows)/nr if nr else None,
            'model_label_coverage':1-sum(r['model_unknown'] for r in rows)/n if n else None,
            'baseline_label_coverage':1-sum(r['base_unknown'] for r in rows)/n if n else None}

def compare(assessed):
    seen=set();ids=set();blocks={m:defaultdict(list) for m in NAMES if m!='baseline'}
    mature=pending=0
    for r in assessed:
        t,pub,aid=r['as_of'],r['published_at'],r['artifact_id']
        if not finite(t) or not finite(pub) or pub<t or t%3600 or type(aid) is not int or aid<=0:
            raise ValueError('Invalid receipt chronology')
        if t in seen or aid in ids:raise ValueError('Duplicate receipt or hour')
        seen.add(t);ids.add(aid)
        rankings=r['rankings'];out=r['outcomes']
        if set(rankings)!=set(NAMES) or any(len(v)!=K or len(set(v))!=K for v in rankings.values()):
            raise ValueError('Unequal or duplicate ranking budget')
        union=set().union(*(set(v) for v in rankings.values()))
        if set(out)!=union or any(v.get('status') not in STATES for v in out.values()):
            raise ValueError('Invalid outcome universe')
        if any(v['status']=='pending' for v in out.values()):
            pending+=1;continue
        mature+=1;day=int(pub//86400);base=set(rankings['baseline'])
        for name,days in blocks.items():
            picks=set(rankings[name]);a=picks-base;b=base-picks
            def state(m):return out[m]['status']
            lo=sum(state(m)=='positive' for m in a)-sum(state(m)!='negative' for m in b)
            hi=sum(state(m)!='negative' for m in a)-sum(state(m)=='positive' for m in b)
            complete=all(state(m)!='unknown' and finite(out[m].get('net_return')) for m in a|b)
            delta=sum(out[m]['net_return'] for m in a)-sum(out[m]['net_return'] for m in b) if complete else 0
            days[day].append({'n':K,'changed':len(a),'lo':lo,'hi':hi,
                              'model_unknown':sum(state(m)=='unknown' for m in picks),
                              'base_unknown':sum(state(m)=='unknown' for m in base),
                              'return_n':K if complete else 0,'return_delta':delta})
    models={}
    for name,days in blocks.items():
        flat=[r for d in sorted(days) for r in days[d]]
        s=summarize(flat)
        daily=[{'utc_day':d,**summarize(days[d])} for d in sorted(days)]
        leave=[summarize([r for x in days if x!=d for r in days[x]]) for d in sorted(days)] if len(days)>1 else []
        bounds=[v['paired_precision_delta_bounds'] for v in leave]
        worst=min(v[0] for v in bounds) if bounds else None
        best=max(v[1] for v in bounds) if bounds else None
        enough=(len(days)>=MIN_DAYS and s['picks_per_arm']>=MIN_PICKS
                and min(s['model_label_coverage'],s['baseline_label_coverage'])>=MIN_LABEL_COVERAGE
                and s['paired_return_support']>=MIN_LABEL_COVERAGE)
        models[name]={**s,'mature_days':len(days),'daily_blocks':daily,
                      'leave_one_day_out_delta_envelope':[worst,best] if bounds else None,
                      'days_with_positive_lower_bound':sum(v['paired_precision_delta_bounds'][0]>0 for v in daily),
                      'sample_gate':'exploratory_only' if enough else 'insufficient',
                      'robust_positive_lower_bound':bool(enough and worst is not None and worst>0 and
                          s['paired_precision_delta_bounds'][0]>0),
                      'promotion_allowed':False}
    return {'mode':'paired_shadow_day_sensitivity_v1','mature_cohorts':mature,'pending_cohorts':pending,
            'models':models,'promotion_allowed':False,
            'limitations':['Identical top-K budgets; common selections cancel in paired differences.',
                           'Unknown labels are bounded, never imputed as failures.',
                           'Return differences use complete differing selections only; common picks cancel.',
                           'UTC-day leave-one-out is sensitivity, not a confidence interval or independent test.',
                           'Multiple models and overlapping horizons; no significance, actual fills or deployment claim.']}
