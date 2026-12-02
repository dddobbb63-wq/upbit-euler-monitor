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
