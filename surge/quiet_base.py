"""Independent quiet-base watch for sparse/newly listed markets.

Hypotheses only: no production eligibility, weights or trading signals change.
Never manufacture a candle or convert unavailable flow into positive evidence.
"""
import math

MIN_HISTORY={'day':21,'h4':41}
STABLE={'KRW-USDT','KRW-USDC','KRW-USD1','KRW-DAI','KRW-USDS','KRW-TUSD','KRW-USDP'}
MAX_WATCH=12

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def test(x,predicate):
    return None if not finite(x) else bool(predicate(x))

def diagnose(row):
    f=row.get('timeframes') or {};q=row.get('data_quality') or {}
    d=f.get('day') or {};h=f.get('h4') or {};one=f.get('h1') or {}
    pattern=h.get('wyckoff') or {}
    flags={
        'daily_compression':test(d.get('bb_prior_width_percentile'),lambda x:0<=x<=.15),
        'h4_compression':test(h.get('bb_prior_width_percentile'),lambda x:0<=x<=.20),
        'daily_obv_recovery':test(d.get('obv_trend20'),lambda x:x>=.20),
        'h4_positive_macd':test(h.get('macd_hist'),lambda x:x>0),
        'range_base':pattern.get('range_base') if type(pattern.get('range_base')) is bool else None,
        'daily_low_volume':test(d.get('rvol20'),lambda x:0<=x<=.8),
    }
    reasons=[];risks=[]
    for name,minimum in MIN_HISTORY.items():
        z=q.get(name) or {}
        if z.get('api_error') or type(z.get('contiguous')) is not int or z['contiguous']<minimum:
            reasons.append(name+'_insufficient_verified_history')
        if z.get('unverified_intervals',0):risks.append(name+'_unverified_intervals')
    if row.get('aggregate_mismatches'):reasons.append('aggregate_mismatch')
    if row.get('trade_warning') is not False:reasons.append('market_warning_or_unknown')
    if row.get('market') in STABLE|{'KRW-BTC','KRW-EUL'}:reasons.append('excluded_market_type')
    if not isinstance(row.get('market'),str) or not row['market'].startswith('KRW-'):reasons.append('not_krw')
    if any(x in (row.get('market_alerts') or []) for x in ('DEPOSIT_AMOUNT_SOARING','GLOBAL_PRICE_DIFFERENCES','CONCENTRATION_OF_SMALL_ACCOUNTS')):
        reasons.append('market_surveillance_risk')
    for name in ('h1','m15'):
        z=q.get(name) or {}
        if z.get('api_error') or not z.get('contiguous'):risks.append(name+'_recent_context_incomplete')
        if z.get('unverified_intervals',0):risks.append(name+'_unverified_intervals')
        if z.get('no_trade_intervals',0):risks.append(name+'_no_trade_intervals')
    for name,x in [('day',d),('h4',h)]:
        if finite(x.get('cmf')) and x['cmf']<0:risks.append(name+'_negative_cmf')
    flow=row.get('trade_flow') or {}
    if flow.get('status')!='verified':risks.append('trade_flow_unverified')
    elif finite(flow.get('buy_value_share')) and flow['buy_value_share']<.45:risks.append('verified_sell_pressure')
    filters=row.get('filters') or {}
    for key in ('liquidity','reliability','long_trend','chase'):
        if filters.get(key)!='pass':risks.append(key+':'+str(filters.get(key,'unknown')))
    # Realized price jumps are separate from the pre-breakout hypothesis.
    observed=row.get('price');closed=row.get('last_closed_price')
    ticker_move=observed/closed-1 if finite(observed) and finite(closed) and observed>0 and closed>0 else None
    late=(filters.get('chase')=='already_moved' or
          test(one.get('return_1'),lambda x:x>=.04) is True or
          test(row.get('last_24h_closed_return'),lambda x:x>=.10) is True or
          test(ticker_move,lambda x:x>=.04) is True)
    support=sum(v is True for v in flags.values())
    core=flags['daily_compression'] is True and flags['h4_compression'] is True and flags['daily_obv_recovery'] is True and flags['h4_positive_macd'] is True
    if reasons:status='blocked'
    elif not core:status='insufficient_pattern'
    elif late:status='late_confirmation'
    elif ticker_move is None or filters.get('chase')!='pass':status='timing_unconfirmed'
    else:status='quiet_base_watch'
    return {'market':row.get('market'),'status':status,'support':support,'flags':flags,'blocked_reasons':reasons,
            'risks':risks,'baseline_score':row.get('score'),'ticker_move_from_closed':ticker_move,
            'signal_eligible':row.get('signal_eligible') is True,
            'evidence':{'day_rsi':d.get('rsi'),'day_obv_trend20':d.get('obv_trend20'),'day_rvol20':d.get('rvol20'),
                        'day_width_percentile':d.get('bb_prior_width_percentile'),'h4_width_percentile':h.get('bb_prior_width_percentile'),
                        'h4_macd_hist':h.get('macd_hist'),'h4_rvol20':h.get('rvol20'),'h1_return':one.get('return_1'),
                        'day_cmf':d.get('cmf'),'h4_cmf':h.get('cmf')}}

def watch(rows):
    from collections import Counter
    results=[diagnose(r) for r in rows]
    # Pattern matches remain visible even if not eligible; do not relabel blocked or
    # already-risen coins as predictions. No optimization on POD outcomes.
    key=lambda r:(-r['support'],r['market'])
    return {'mode':'quiet_base_research_only','version':1,'counts':dict(Counter(r['status'] for r in results)),
            'rankings':sorted([r for r in results if r['status']=='quiet_base_watch'],key=key)[:MAX_WATCH],
            'timing_unconfirmed':sorted([r for r in results if r['status']=='timing_unconfirmed'],key=key)[:MAX_WATCH],
            'late_confirmations':sorted([r for r in results if r['status']=='late_confirmation'],key=key)[:MAX_WATCH],
            'blocked_matches':sorted([r for r in results if r['status']=='blocked' and r['support']>=4],key=key)[:MAX_WATCH],
            'limitations':['Heuristic hypothesis motivated by a known event; not independent validation.',
                           'Negative CMF, thin liquidity and missing flow are risks, not accumulation proof.',
                           'No live promotion, probability or orders. Raw coverage unchanged.']}
