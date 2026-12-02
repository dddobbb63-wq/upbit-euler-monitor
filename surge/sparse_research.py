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
