"""Frozen-snapshot candidate expansion experiment, never a live eligibility override."""
from collections import Counter
from surge.shadow_quality import dormant_watch, phase, number
from surge.quiet_base import diagnose as quiet
from surge.readable_snapshot import STABLE

BUDGET=3
SURVEILLANCE={'DEPOSIT_AMOUNT_SOARING','GLOBAL_PRICE_DIFFERENCES',
              'CONCENTRATION_OF_SMALL_ACCOUNTS'}


def gap_context(row):
    q=row.get('data_quality') or {}
    event=row.get('trade_event_research') or {}
    return [n for n in ('h1','m15')
            if not (q.get(n) or {}).get('api_error')
            and (q.get(n) or {}).get('unverified_intervals')==0
            and number((q.get(n) or {}).get('no_trade_intervals'))
            and q[n]['no_trade_intervals']>0
            and (event.get(n) or {}).get('status')=='research_trade_event_context'
            and number(event[n].get('observed')) and event[n]['observed']>=45]


def classify(row):
    m=row['market'];f=row.get('filters') or {};tf=row.get('timeframes') or {}
    flow=row.get('trade_flow') or {}
    result={'market':m,'families':[],'known_gap_frames':gap_context(row),
            'baseline_score':row.get('score'),'research_only':True}
    def finish(status,*reasons):
        return dict(result,status=status,reasons=list(reasons))
    if m in STABLE|{'KRW-BTC','KRW-EUL'} or not m.startswith('KRW-'):
        return finish('blocked','excluded_market')
    if row.get('trade_warning') is not False or set(row.get('market_alerts') or [])&SURVEILLANCE:
        return finish('blocked','warning_or_surveillance')
    if row.get('aggregate_mismatches'):
        return finish('blocked','aggregate_mismatch')
    if f.get('liquidity')!='pass':
        return finish('liquidity_risk','liquidity_not_passed')
    if f.get('chase')=='already_moved':
        return finish('late_only','already_moved')
    if f.get('chase')!='pass':
        return finish('timing_unknown','chase_not_verified')
    close=row.get('last_closed_price');price=row.get('price')
    if not all(number(x) and x>0 for x in (close,price)):
        return finish('timing_unknown','missing_price')
    drift=price/close-1
    if drift>=.03:return finish('late_only','price_already_moved')
    if drift<-.03:return finish('blocked','downside_drift')
    if flow.get('status')=='verified' and number(flow.get('buy_value_share')) and flow['buy_value_share']<.45:
        return finish('blocked','verified_sell_pressure')
    p=phase(row)
    if p['late']:return finish('late_only','late_phase')
    q=row.get('data_quality') or {}
    for n in ('day','h4','h1','m15'):
        z=q.get(n) or {}
        if z.get('api_error') or type(z.get('unverified_intervals')) is not int or z['unverified_intervals']!=0:
            return finish('data_unknown',n+'_unverified')
    if f.get('reliability')!='pass' and not result['known_gap_frames']:
        return finish('data_unknown','no_verified_gap_explanation')
    dormant=dormant_watch(row)
    if dormant['status']=='dormant_base_watch':
        result['families'].extend(dormant['families'])
    if quiet(row)['status']=='quiet_base_watch':
        result['families'].append('quiet_base')
    if result['known_gap_frames'] and 'verified_buy_pressure' in p['early']:
        result['families'].append('verified_gap_buy_pressure')
    if not result['families']:
        return finish('no_pattern','independent_pattern_not_confirmed')
    result['families']=sorted(set(result['families']))
    result['support']=len(result['families'])+len(p['early'])
    return finish('additional_research_watch','not_a_live_signal')


def select_before_labels(source,report):
    # Only markets absent from the common ML candidate pool, not just outside top K.
    original={r['market'] for r in report['predictions']}
    rows=[classify(r) for r in source if r['market'] not in original]
    eligible=sorted((r for r in rows if r['status']=='additional_research_watch'),
                    key=lambda r:(-r['support'],r['market']))
    return {'rows':rows,'picks':[r['market'] for r in eligible[:BUDGET]],
            'status_counts':dict(Counter(r['status'] for r in rows))}


def evaluate(plan,labels,baseline):
    # Extra research budget is separate. Report label coverage and incremental
    # hits, not an unfair comparison against the original three predictions.
    picks=plan['picks'];states=Counter(labels.get(m,'unknown') for m in picks)
    baseline_states=Counter(labels.get(m,'unknown') for m in baseline)
    incremental=sum(labels.get(m)=='positive' and m not in baseline for m in picks)
    groups={}
    for r in plan['rows']:
        groups.setdefault(r['status'],Counter())[labels.get(r['market'],'unknown')]+=1
    n=len(picks)
    return {'mode':'retrospective_expansion_research_only','extra_budget':BUDGET,
            'picks':picks,'pick_outcomes':dict(states),'baseline_picks':baseline,
            'baseline_outcomes':dict(baseline_states),'additional_known_hits':incremental,
            'precision_bounds':[states['positive']/n,(states['positive']+states['unknown'])/n] if n else None,
            'status_counts':plan['status_counts'],
            'status_outcomes':{k:dict(v) for k,v in groups.items()},
            'promotion_allowed':False,
            'limitations':['Hypothesis selected after prior misses were observed; not independent validation.',
                           'Additional budget, not equal-budget model improvement.',
                           'Unknown labels are not failures; low liquidity and warning gates retained.']}
