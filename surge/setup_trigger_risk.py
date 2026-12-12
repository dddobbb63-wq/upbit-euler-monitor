"""Fixed research-only setup/trigger/risk hypothesis; no live rank changes."""
from surge.frozen_hypothesis_comparison import frame, number, paired, BUDGET
from surge.gpt_handoff import EXCLUDED
from surge.market import utc

VERSION=1

def unit(x):
    return max(0.,min(1.,x))

def score(row):
    f=row.get('filters') or {}
    if (row['market'] in EXCLUDED or not row['market'].startswith('KRW-')
        or row.get('trade_warning') is not False or row.get('market_alerts')
        or row.get('aggregate_mismatches') or row.get('signal_eligible') is not True
        or any(f.get(k)!='pass' for k in ('liquidity','chase','reliability','market_warning'))):
        return None
    h=frame(row,'h1',('bb_prior_width_percentile','rvol20','return_1','cmf','rsi'))
    h4=frame(row,'h4',('bb_prior_width_percentile','btc_relative_strength'))
    m=frame(row,'m15',('rvol20','return_1'))
    flow=row.get('trade_flow') or {}
    if h is None or h4 is None or m is None or flow.get('status')!='verified':
        return None
    if not all(number(flow.get(k)) for k in ('buy_value_share','cvd_krw','trade_count')):
        return None
    try:
        start=utc(flow['start_utc']).timestamp()
        end=utc(flow['end_utc']).timestamp()
        asof=utc(row['as_of_utc']).timestamp()
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError):
        return None
    buy=flow['buy_value_share']
    if (end!=asof or end-start!=3600 or not 0<=buy<=1 or flow['trade_count']<20
        or not 0<=h['bb_prior_width_percentile']<=1 or not 0<=h4['bb_prior_width_percentile']<=1
        or min(h['rvol20'],m['rvol20'])<0 or not 0<=h['rsi']<=100):
        return None
    if (buy>.5 and flow['cvd_krw']<0) or (buy<.5 and flow['cvd_krw']>0):
        return None
    setup=100*(.35*(1-h4['bb_prior_width_percentile'])+
               .30*(1-h['bb_prior_width_percentile'])+
               .20*unit(.5+h4['btc_relative_strength']/.12)+.15*unit(.5+h['cmf']))
    trigger=100*(.35*unit((buy-.45)/.30)+.25*unit((m['rvol20']-1)/3)+
                 .15*unit((h['rvol20']-1)/3)+.15*unit(m['return_1']/.02)+
                 .10*unit(h['return_1']/.03))
    risk=100*(.40*unit((.55-buy)/.30)+.25*unit((h['rsi']-60)/25)+
              .20*unit(max(h['return_1'],0)/.06)+.15*unit(-h['cmf']/.30))
    total=.45*setup+.55*trigger-.5*risk
    return {'setup':round(setup,4),'trigger':round(trigger,4),'risk':round(risk,4),
            'combined':round(max(0.,total),4),'confidence':'required_inputs_verified',
            'promotion_allowed':False}

def plan(source):
    rows={}
    for row in source:
        m=row['market']
        if m in rows:raise ValueError('Duplicate market')
        forecast=row.get('forecast') or {}
        base=forecast.get('surge_4h') if forecast.get('version')==2 else None
        s=score(row)
        if s is not None and number(base):
            rows[m]={'baseline':base,**s}
        else:rows[m]=None
    return rows

def evaluate(rows,labels,returns):
    expected={m for m in rows if m.startswith('KRW-') and m not in ('KRW-BTC','KRW-EUL')}
    if set(labels)!=expected or any(v not in ('positive','negative','unknown') for v in labels.values()):
        raise ValueError('Invalid outcome universe')
    pool=[m for m in expected if rows[m] is not None]
    baseline=sorted(pool,key=lambda m:(-rows[m]['baseline'],m))[:BUDGET]
    proposed=sorted(pool,key=lambda m:(-rows[m]['combined'],m))[:BUDGET]
    return {'mode':'setup_trigger_risk_replay_v1','feature_ready':len(pool),
            'feature_unknown':len(expected)-len(pool),
            'selected_scores':{m:rows[m] for m in proposed},
            **paired(proposed,baseline,labels,returns),'promotion_allowed':False}

def aggregate(cohorts):
    seen=set();days=set();n=hp=hu=bp=bu=lo=hi=ready=unknown=rn=0;rd=0.
    for c in cohorts:
        t=c['as_of']
        if t in seen:raise ValueError('Duplicate hour')
        seen.add(t);r=c['setup_trigger_risk'];a,b=r['hypothesis'],r['baseline']
        if a['n']!=b['n']:raise ValueError('Unequal budgets')
        n+=a['n'];hp+=a['positive'];hu+=a['unknown'];bp+=b['positive'];bu+=b['unknown']
        lo+=r['paired_hit_delta_bounds'][0];hi+=r['paired_hit_delta_bounds'][1]
        ready+=r['feature_ready'];unknown+=r['feature_unknown']
        if a['n']:days.add(int(t//86400))
        if r['paired_return_count']:
            rn+=r['paired_return_count'];rd+=r['paired_return_delta_sum']
    return {'mode':'setup_trigger_risk_summary_v1','hours':len(seen),'selected_days':len(days),
            'selected_per_arm':n,'feature_ready':ready,'feature_unknown':unknown,
            'hypothesis_precision_bounds':[hp/n,(hp+hu)/n] if n else None,
            'baseline_precision_bounds':[bp/n,(bp+bu)/n] if n else None,
            'paired_precision_delta_bounds':[lo/n,hi/n] if n else None,
            'paired_return_count':rn,'paired_mean_modeled_net_return_delta':rd/rn if rn else None,
            'sample_gate':'exploratory_only' if len(days)>=10 and n>=30 and max(hu,bu)<=.05*n and rn>=.95*n else 'insufficient',
            'promotion_allowed':False,
            'limitations':['Fixed exploratory weights, retrospective replay only.',
                           'Same feature-ready pool and top-three budget, not whole-universe recall.',
                           'Hourly signed flow only; no asynchronous fast receipt or orderbook substitution.',
                           'Modeled returns, not fills; overlapping horizons.']}
