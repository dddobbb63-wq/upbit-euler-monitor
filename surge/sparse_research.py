"""Opt-in research normalization; never alters raw exchange storage."""
from surge.market import Candle, Window, window, iso

def sparse_window(frame, as_of, bars, ranges, suspect=()):
    bars, ranges, suspect = list(bars), list(ranges), set(suspect)
    raw = window(frame, as_of, bars, ranges, suspect)
    end = frame.floor(as_of)
    start = frame.shift(end, -frame.count)
    observed = {b.t: b for b in bars if start <= b.t < end}
    recent, synthetic = [], []
    for i in range(frame.count):
        t = frame.shift(start, i)
        if t in suspect:
            recent, synthetic = [], []
        elif t in observed:
            recent.append(observed[t])
        elif recent and any(a <= t < b for a, b in ranges):
            p = recent[-1].close
            recent.append(Candle(t, p, p, p, p, 0., 0.))
            synthetic.append(t)
        else:
            recent, synthetic = [], []
    quality = dict(raw.quality, normalized_contiguous=len(recent),
                   synthetic_intervals=len(synthetic),
                   synthetic_utc=[iso(t) for t in synthetic],
                   no_trade_ratio=raw.quality['no_trade_intervals']/frame.count)
    return Window(recent, quality)


def research_features(frame, as_of, bars, ranges, suspect=(), btc=()):
    """Return separate research features and raw/normalized coverage metadata."""
    from surge.indicators import indicators
    view = sparse_window(frame, as_of, bars, ranges, suspect)
    return {'features': indicators(view.bars, btc), 'quality': view.quality}


def research_trade_flow(client, market, end, view, max_pages=8, now=None):
    """Reconcile ticks against actual and explicitly verified zero-volume slots."""
    from surge.ingest import trade_flow
    if end % 3600:
        raise ValueError('hour boundary required')
    bars = [b for b in view.bars if end-3600 <= b.t < end]
    if [b.t for b in bars] != list(range(end-3600, end, 900)):
        bars = []
    elif any(b.volume == 0 and iso(b.t) not in view.quality.get('synthetic_utc', []) for b in bars):
        bars = []
    return trade_flow(client, market, end, bars, max_pages=max_pages, now=now)


def reversal_priority(features, quality):
    """Experimental setup ranking, not a probability or executable signal."""
    from surge.forecast import bounded
    day, week, hour, fast = (features.get(k) or {} for k in ('day','week','h1','m15'))
    if any((quality.get(k) or {}).get('api_error') for k in ('day','week','h1','m15')):
        return None
    required = (week.get('rsi'), day.get('rvol20'), day.get('bb_prior_width_percentile'),
                day.get('macd_hist'), hour.get('rvol20'), fast.get('rvol20'))
    if any(x is None for x in required):
        return None
    if week['rsi'] > 40 or day['rvol20'] < 1.5:
        return None
    spring = bool((day.get('wyckoff') or {}).get('spring_reclaim'))
    points = (25*spring + 25*bounded((day['rvol20']-1)/3)
              + 20*bounded((40-week['rsi'])/20)
              + 15*(1-bounded(day['bb_prior_width_percentile']))
              + 10*bounded((max(hour['rvol20'],fast['rvol20'])-1)/3)
              + 5*bool(day['macd_hist'] > 0))
    return {'score': round(points,2), 'status':'research_only',
            'requires_trade_confirmation':True,
            'no_trade_ratio':(quality.get('m15') or {}).get('no_trade_ratio')}


def select_research_watch(rows, observed_at, decision_at, limit=12):
    """Bounded attention queue; alerts never override trading risk gates."""
    if observed_at > decision_at:
        raise ValueError('market alerts not yet observable')
    ranked = []
    for row in rows:
        alerts = set(row.get('market_alerts') or ())
        setup = row.get('sparse_reversal') or {}
        volume_alert = 'TRADING_VOLUME_SOARING' in alerts
        burst = row.get('sparse_burst') or {}
        if not volume_alert and not setup and not burst:
            continue
        ranked.append({'market':row['market'], 'volume_alert':volume_alert,
                       'alerts':sorted(alerts), 'setup_score':max(setup.get('score',0),burst.get('score',0)),
                       'trade_warning':bool(row.get('trade_warning')),
                       'status':'attention_only'})
    ordered = sorted(ranked,key=lambda r:(not r['volume_alert'], -(r['setup_score'] or 0),r['market']))
    # All volume alerts are retained in the attention ledger; API budget is separate.
    return ordered[:max(sum(r['volume_alert'] for r in ordered),max(0,min(24,limit)))]


def due_intraday_tasks(markets, as_of, last_completed):
    """Independent closed-slot refresh plan; caller must persist successful coverage."""
    from surge.market import FRAMES
    tasks = []
    for market in sorted(set(markets)):
        for name in ('m5','m15'):
            end = FRAMES[name].floor(as_of)
            if last_completed.get((market,name),-1) < end:
                tasks.append((market,name,end))
    return tasks


def reversal_diagnostics(features, quality):
    keys = {'week':('rsi',),'day':('rvol20','bb_prior_width_percentile','macd_hist'),
            'h1':('rvol20',),'m15':('rvol20',)}
    reasons = []
    for frame, fields in keys.items():
        if (quality.get(frame) or {}).get('api_error'):
            reasons.append(frame+':api_error')
        for field in fields:
            if (features.get(frame) or {}).get(field) is None:
                reasons.append(frame+':missing_'+field)
    if not reasons:
        if features['week']['rsi'] > 40:
            reasons.append('weekly_rsi_above_threshold')
        if features['day']['rvol20'] < 1.5:
            reasons.append('daily_volume_below_threshold')
    return reasons


def sparse_burst(features, quality):
    """Independent sparse-market attention score; not a trading signal."""
    q = quality.get('m15') or {}
    fast = features.get('m15') or {}
    day = features.get('day') or {}
    ratio = q.get('no_trade_ratio')
    if q.get('api_error') or ratio is None or ratio < .05:
        return None
    if fast.get('rvol20') is None or day.get('rvol20') is None:
        return None
    if max(fast['rvol20'],day['rvol20']) < 2:
        return None
    score = 30*min(1,ratio/.25)+40*min(1,fast['rvol20']/5)+30*min(1,day['rvol20']/4)
    return {'score':round(score,2),'status':'attention_only','requires_trade_confirmation':True}
