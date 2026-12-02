"""Indicators computed from a contiguous suffix of completed candles."""

import math
from statistics import median


def ema(values, period):
    if len(values) < period:
        return []
    current = sum(values[:period]) / period
    result = [current]
    factor = 2 / (period + 1)
    for value in values[period:]:
        current += (value - current) * factor
        result.append(current)
    return result


def wilder(values, period=14):
    if len(values) < period:
        return []
    current = sum(values[:period]) / period
    result = [current]
    for value in values[period:]:
        current += (value - current) / period
        result.append(current)
    return result


def last(values):
    return values[-1] if values else None


def oscillators(bars, close):
    moves = [b - a for a, b in zip(close, close[1:])]
    gain = wilder([max(d, 0) for d in moves])
    loss = wilder([max(-d, 0) for d in moves])
    rsi = [100 * g / (g + l) if g + l else 50 for g, l in zip(gain, loss)]
    # A pivot needs two candles on each side, all completed by the signal time.
    lows = [i for i in range(max(14, len(bars) - 50), len(bars) - 2)
            if all(bars[i].low < bars[j].low for j in (i - 2, i - 1, i + 1, i + 2))]
    divergence = None
    if len(lows) >= 2:
        a, b = lows[-2:]
        divergence = (len(bars) - 1 - b <= 12 and bars[b].low < bars[a].low
                      and rsi[b - 14] > rsi[a - 14] + 2)
    fast, slow = ema(close, 12), ema(close, 26)
    macd = [a - b for a, b in zip(fast[14:], slow)]
    signal = ema(macd, 9)
    hist = [m - s for m, s in zip(macd[8:], signal)]
    return {
        'rsi': last(rsi), 'rsi_bullish_divergence': divergence, 'macd': last(macd),
        'macd_signal': last(signal), 'macd_hist': last(hist),
        'macd_hist_rising': hist[-1] > hist[-2] if len(hist) >= 2 else None,
    }


def directional(bars):
    tr, plus, minus = [], [], []
    for previous, bar in zip(bars, bars[1:]):
        tr.append(max(bar.high - bar.low, abs(bar.high - previous.close), abs(bar.low - previous.close)))
        up, down = bar.high - previous.high, previous.low - bar.low
        plus.append(up if up > max(down, 0) else 0)
        minus.append(down if down > max(up, 0) else 0)
    atr = wilder(tr)
    pdi = [100 * n / d if d else 0 for n, d in zip(wilder(plus), atr)]
    mdi = [100 * n / d if d else 0 for n, d in zip(wilder(minus), atr)]
    adx = wilder([100 * abs(p - m) / (p + m) if p + m else 0 for p, m in zip(pdi, mdi)])
    return {'atr': last(atr), 'plus_di': last(pdi), 'minus_di': last(mdi), 'adx': last(adx)}


def bands(close):
    result = {'bb_lower': None, 'bb_middle': None, 'bb_upper': None,
              'bb_width': None, 'bb_prior_width_percentile': None, 'bb_squeeze_release': None}
    if len(close) < 20:
        return result
    scaled = [price / close[-1] for price in close[-61:]]
    windows = []
    for i in range(19, len(scaled)):
        sample = scaled[i - 19:i + 1]
        mid = sum(sample) / 20
        deviation = math.sqrt(sum((x - mid) ** 2 for x in sample) / 20)
        windows.append((mid, deviation, 4 * deviation / mid))
    mid, deviation, width = windows[-1]
    result.update(bb_lower=(mid - 2 * deviation) * close[-1], bb_middle=mid * close[-1],
                  bb_upper=(mid + 2 * deviation) * close[-1], bb_width=width)
    if len(windows) >= 22:
        previous = windows[-2][2]
        baseline = windows[:-2]
        percentile = sum(w[2] < previous for w in baseline) / len(baseline)
        result.update(bb_prior_width_percentile=percentile,
                      bb_squeeze_release=percentile <= 0.25 and width > previous)
    return result


def midrange(bars, count):
    if len(bars) >= count:
        return (max(bar.high for bar in bars[-count:]) + min(bar.low for bar in bars[-count:])) / 2
    return None


def cloud(bars):
    tenkan, kijun = midrange(bars, 9), midrange(bars, 26)
    past = bars[:-26]
    past_fast, past_slow = midrange(past, 9), midrange(past, 26)
    return {
        'ichimoku_tenkan': tenkan, 'ichimoku_kijun': kijun,
        'ichimoku_span_a_projected': (tenkan + kijun) / 2 if kijun is not None else None,
        'ichimoku_span_b_projected': midrange(bars, 52),
        'ichimoku_cloud_a_now': (past_fast + past_slow) / 2 if past_slow is not None else None,
        'ichimoku_cloud_b_now': midrange(past, 52),
        'ichimoku_chikou_vs_close_26': bars[-1].close / bars[-27].close - 1 if len(bars) > 26 else None,
    }


def participation(bars):
    result = {'cmf': None, 'vwap20': None, 'obv': None, 'obv_trend20': None,
              'rvol20': None, 'median_value20': None}
    if len(bars) >= 2:
        flow = [((b.close > a.close) - (b.close < a.close)) * b.volume
                for a, b in zip(bars, bars[1:])]
        result['obv'] = sum(flow)
        if len(flow) >= 20:
            denominator = sum(b.volume for b in bars[-20:])
            result['obv_trend20'] = sum(flow[-20:]) / denominator if denominator else None
    if len(bars) >= 20:
        sample = bars[-20:]
        volume = sum(bar.volume for bar in sample)
        mf = sum((2 * bar.close - bar.high - bar.low) / (bar.high - bar.low) * bar.volume
                 for bar in sample if bar.high > bar.low)
        if volume:
            result.update(cmf=mf / volume, vwap20=sum(bar.value for bar in sample) / volume)
    if len(bars) >= 21:
        normal = median([bar.value for bar in bars[-21:-1]])
        result.update(median_value20=normal, rvol20=bars[-1].value / normal if normal else None)
    return result


def levels(bars, depth):
    close = bars[-1].close
    result = {'observed_low': min(b.low for b in bars), 'distance_from_observed_low': None,
              'resistance20': None, 'breakout20': None, 'volume_profile_poc': None,
              'volume_profile_overhead': None, 'next_resistance': None, 'headroom': None}
    result['distance_from_observed_low'] = close / result['observed_low'] - 1
    if len(bars) < 21:
        return result
    past = bars[-depth - 1:-1]
    resistance = max(bar.high for bar in past[-20:])
    lo, hi = min(bar.low for bar in past), max(bar.high for bar in past)
    bins = [0.0] * 20
    step = (hi - lo) / len(bins)
    overhead = None
    if step and any(bar.value > 0 for bar in past):
        for bar in past:
            typical = (bar.high + bar.low + bar.close) / 3
            bins[min(len(bins) - 1, int((typical - lo) / step))] += bar.value
        centers = [lo + (i + 0.5) * step for i in range(len(bins))]
        result['volume_profile_poc'] = centers[bins.index(max(bins))]
        overhead = next((p for p, v in zip(centers, bins) if p > close and v >= max(bins) * 0.55), None)
    pivots = [b.high for a, b, c in zip(past, past[1:], past[2:])
              if b.high > max(a.high, c.high, close)]
    nearest = min((p for p in [resistance, overhead, *pivots] if p is not None and p > close), default=None)
    result.update(resistance20=resistance, breakout20=close > resistance,
                  volume_profile_overhead=overhead, next_resistance=nearest,
                  headroom=nearest / close - 1 if nearest else None)
    return result


def wyckoff(bars, values):
    if len(bars) < 45:
        return None
    baseline, recent = bars[-45:-5], bars[-5:]
    support, ceiling = min(b.low for b in baseline), max(b.high for b in baseline)
    current = recent[-1]
    spring = any(b.low < support and b.close > support for b in recent) and current.close > support
    base = (ceiling - support) / support <= 0.18
    strength = current.close > ceiling and (values['rvol20'] or 0) >= 1.5
    absorption = (values['cmf'] is not None and values['obv_trend20'] is not None
                  and values['cmf'] > 0.05 and values['obv_trend20'] > 0.05)
    return {'range_base': base, 'spring_reclaim': spring,
            'sign_of_strength': strength, 'absorption': absorption}


def relative(bars, btc, slots):
    if len(bars) <= slots or len(btc) <= slots:
        return None
    if (bars[-1].t, bars[-1 - slots].t) != (btc[-1].t, btc[-1 - slots].t):
        return None
    return (bars[-1].close / bars[-1 - slots].close) / (btc[-1].close / btc[-1 - slots].close) - 1


def indicators(bars, btc=(), rs_slots=12, profile_depth=60):
    if not bars:
        return None
    close = [bar.close for bar in bars]
    result = {
        'close': close[-1], 'return_1': close[-1] / close[-2] - 1 if len(close) >= 2 else None,
        'ema': {str(p): last(ema(close, p)) for p in (5, 20, 60, 120)},
        'btc_relative_strength': relative(bars, btc, rs_slots),
    }
    result.update(oscillators(bars, close))
    result.update(directional(bars))
    result.update(bands(close))
    result.update(cloud(bars))
    result.update(participation(bars))
    result.update(levels(bars, profile_depth))
    result['wyckoff'] = wyckoff(bars, result)
    return result
