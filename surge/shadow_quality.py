"""Point-in-time quality and pre-breakout diagnostics; never modify model weights."""
import math
from surge.market import utc

MIN_COVERAGE=.95
RECOVERY_AGE=75*60
PRICE_DRIFT=.03
MAX_TICK_AGE=120

def number(x):
    return type(x) in (int,float) and math.isfinite(x)

def coverage(rows):
    if not rows:raise ValueError('Empty market snapshot')
    n=sum((r.get('data_quality') or {}).get('h1',{}).get('contiguous',0)>0
          and not (r.get('data_quality') or {}).get('h1',{}).get('api_error') for r in rows)
    return {'market_count':len(rows),'fresh_h1_count':n,'fresh_fraction':n/len(rows)}

def coverage_details(rows,asof):
    """Separate proven inactivity from unknown latest-hour data, without filling bars."""
    from collections import Counter
    from surge.market import iso
    base=coverage(rows)
    if len({r['market'] for r in rows})!=len(rows):raise ValueError('Duplicate markets')
    latest=iso(asof-3600)
    states={};flow=Counter()
    for r in rows:
        q=(r.get('data_quality') or {}).get('h1') or {}
        if q.get('api_error'):state='api_error'
        elif q.get('contiguous',0)>0:state='fresh_candle'
        elif (q.get('contiguous')==0 and q.get('unverified_intervals')==0
              and all(type(q.get(k)) is int and q[k]>=0 for k in ('expected','observed','no_trade_intervals'))
              and q['expected']>0 and q['observed']+q['no_trade_intervals']==q['expected']
              and q['no_trade_intervals']>0 and latest in q.get('recent_no_trade_utc',[])
              and not any(i.get('parent')=='h1' or i.get('child')=='h1' for i in r.get('aggregate_mismatches',[]))):
            state='known_no_trade'
        else:state='unverified_latest_hour'
        states[r['market']]=state
        f=r.get('trade_flow') or {}
        flow['verified' if f.get('status')=='verified' else str(f.get('reason') or 'unknown')]+=1
    counts=Counter(states.values())
    known=counts['fresh_candle']+counts['known_no_trade']
    return {**base,'known_no_trade_count':counts['known_no_trade'],
            'known_latest_hour_count':known,'known_latest_hour_fraction':known/len(rows),
            'unknown_latest_hour_count':len(rows)-known,'states':dict(counts),
            'nonfresh_markets':{m:s for m,s in states.items() if s!='fresh_candle'},
            'trade_flow_reasons':dict(flow),
            'limitations':'Archive coverage evidence only; known inactivity is not a usable candle or verified trade flow.'}

def quality(rows,asof,now):
    q=coverage(rows)
    reasons=[]
    if now-asof>90*60:reasons.append('stale_source')
    elif int(now//3600)*3600!=asof:reasons.append('previous_hour_snapshot')
    if q['fresh_fraction']<MIN_COVERAGE:reasons.append('low_market_coverage')
    q.update(reasons=reasons,candle_age_seconds=now-asof,within_30m=now-asof<=1800)
    return q

def recovery_needed(report,age,details=None):
    n=report.get('market_count');f=report.get('fresh_h1_count')
    if type(n)!=int or type(f)!=int or not 0<=f<=n or n<=0:raise ValueError('Invalid report coverage')
    if details is not None:
        if details['market_count']!=n or details['fresh_h1_count']!=f:raise ValueError('Coverage mismatch')
        f=details['known_latest_hour_count']
    return age>=RECOVERY_AGE or f/n<MIN_COVERAGE

def phase(row):
    """Transparent, uncalibrated flags from the original snapshot only."""
    tf=row.get('timeframes') or {};h=tf.get('h1') or {};m=tf.get('m15') or {};h4=tf.get('h4') or {}
    flow=row.get('trade_flow') or {}
    buy=flow.get('buy_value_share') if flow.get('status')=='verified' else None
    late=[];early=[];risk=[]
    rsi=h.get('rsi');ret=h.get('return_1');rv=h.get('rvol20');cmf=h.get('cmf')
    if number(rsi) and rsi>=68:late.append('h1_rsi_high')
    if number(ret) and ret>=.04:late.append('h1_already_up_4pct')
    if number(rv) and rv>=5 and h4.get('breakout20') is True:late.append('volume_spike_after_breakout')
    if number(buy) and buy<.45:risk.append('verified_sell_pressure')
    if number(cmf) and cmf<0:risk.append('negative_h1_cmf')
    if number(buy) and buy>=.55:early.append('verified_buy_pressure')
    if number(cmf) and cmf>.05:early.append('positive_h1_cmf')
    if number(h.get('bb_prior_width_percentile')) and h['bb_prior_width_percentile']<=.25:early.append('compressed_h1_band')
    if (m.get('wyckoff') or {}).get('absorption') is True:early.append('m15_absorption')
    if number(rv) and 1.3<=rv<5:early.append('moderate_volume_expansion')
    if buy is None:risk.append('trade_flow_unverified')
    label='late_or_chase_risk' if late else 'sell_pressure' if 'verified_sell_pressure' in risk else 'early_accumulation_watch' if len(early)>=2 else 'unconfirmed'
    return {'phase':label,'early':early,'late':late,'risk':risk}

def price_check(rows,markets,tickers,observed_at):
    refs={r['market']:r for r in rows}
    if len({t.get('market') for t in tickers})!=len(tickers):raise ValueError('Duplicate ticker')
    data={t.get('market'):t for t in tickers};result={}
    for m in sorted(set(markets)):
        r=refs[m];t=data.get(m) or {};price=t.get('trade_price');base=r.get('price');stamp=t.get('trade_timestamp')
        if not all(number(v) for v in (price,base,stamp)) or price<=0 or base<=0 or not 0<=observed_at-stamp/1000<=MAX_TICK_AGE:
            result[m]={'status':'unverified_or_old_trade'};continue
        drift=price/base-1
        result[m]={'status':'price_moved' if abs(drift)>=PRICE_DRIFT else 'within_band','price':price,'reference_price':base,'drift':drift,'trade_timestamp_ms':stamp}
    return result

def frame_verified(row,name):
    q=(row.get('data_quality') or {}).get(name) or {}
    return (type(q.get('contiguous')) is int and q['contiguous']>0
            and q.get('unverified_intervals')==0 and not q.get('api_error'))

def indicator_suffix_verified(row,name):
    # Indicators in scoring use only the latest contiguous suffix. A short
    # listing's unknown older history is not part of those calculations.
    q=(row.get('data_quality') or {}).get(name) or {}
    return (type(q.get('contiguous')) is int and q['contiguous']>=45
        and type(q.get('observed')) is int and q['observed']>=q['contiguous']
        and not q.get('api_error')
        and not any(i.get('parent')==name or i.get('child')==name for i in row.get('aggregate_mismatches',[])))

def dormant_watch(row):
    """Research-only two pattern families. Missing candles never become signals."""
    tf=row.get('timeframes') or {}; q=row.get('data_quality') or {}
    flags=[]; ignored=[]; suffix_only=[]
    for name in ('h4','day'):
        f=tf.get(name) or {}
        if not frame_verified(row,name):
            if not indicator_suffix_verified(row,name):
                ignored.append(name);continue
            suffix_only.append(name)
        rv=f.get('rvol20'); bb=f.get('bb_prior_width_percentile')
        if number(rv) and 0<=rv<=.3:flags.append(name+'_volume_drought')
        if number(bb) and 0<=bb<=.25:flags.append(name+'_compression')
        if number(f.get('macd_hist')) and f['macd_hist']>0:flags.append(name+'_macd_positive')
        if f.get('macd_hist_rising') is True:flags.append(name+'_macd_rising')
        if number(f.get('obv_trend20')) and f['obv_trend20']>=.2:flags.append(name+'_obv_growth')
        w=f.get('wyckoff') or {}
        if w.get('spring_reclaim') is True:flags.append(name+'_spring')
        if w.get('range_base') is True:flags.append(name+'_range_base')
    def has(suffix):return any(x.endswith(suffix) for x in flags)
    compressed=has('_compression')
    drought=has('_volume_drought')
    macd=has('_macd_positive') or has('_macd_rising')
    obv=has('_obv_growth')
    spring=has('_spring')
    h1=(tf.get('h1') or {}).get('return_1')
    already_moved=frame_verified(row,'h1') and number(h1) and h1>=.05
    family=[]
    if compressed and drought:family.append('pod_drought_base')
    if compressed and obv and (macd or spring):family.append('fluent_accumulation_recovery')
    if already_moved:status='already_moved'
    elif family:status='dormant_base_watch'
    else:status='unconfirmed'
    gap_frames=[n for n in ('h1','m15') if frame_verified(row,n) and (q.get(n) or {}).get('no_trade_intervals',0)>0]
    day=q.get('day') or {}
    short_history=(type(day.get('observed')) is int and day['observed']<200)
    return {'flags':flags,'families':family,'status':status,'coverage_checked':not ignored and not suffix_only,
        'verified_indicator_suffix_only':suffix_only,
        'unverified_frames':ignored,'known_no_trade_frames':gap_frames,
        'short_history_proxy':short_history,'research_only':True,
        'live_eligible':row.get('signal_eligible') is True}

def trade_event_context(bars,q,frame,end):
    """Indicators on actual observed trades, not synthetic fixed-time candles."""
    from surge.indicators import oscillators,participation,bands
    if (q.get('api_error') or q.get('unverified_intervals')!=0 or
        type(q.get('no_trade_intervals')) is not int or q['no_trade_intervals']<=0):
        return {'status':'not_verified_gap_context'}
    start=frame.shift(end,-frame.count)
    ordered=sorted(bars,key=lambda b:b.t)
    if (len(ordered)!=q.get('observed') or len({b.t for b in ordered})!=len(ordered)
        or any(not start<=b.t<end or b.t!=frame.floor(b.t) for b in ordered)
        or len(ordered)+q['no_trade_intervals']!=frame.count):
        return {'status':'inconsistent_gap_context'}
    if len(ordered)<45:return {'status':'insufficient_trade_events','observed':len(ordered)}
    close=[b.close for b in ordered]
    return {'status':'research_trade_event_context','observed':len(ordered),
        'no_trade_intervals':q['no_trade_intervals'],'last_trade_candle_age_seconds':end-ordered[-1].t,
        'actual_event_span_seconds':ordered[-1].t-ordered[-45].t,
        'oscillators':oscillators(ordered,close),'participation':participation(ordered),
        'bands':bands(close),'limitations':'Event-indexed indicators, not regular time intervals; never substitute into live model.'}
