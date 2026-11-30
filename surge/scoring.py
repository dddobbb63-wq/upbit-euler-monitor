"""Surge ranking and independent eligibility filters."""

from datetime import datetime
from functools import lru_cache

from collect import score as euler_score
from surge.forecast import forecast_scores
from surge.indicators import indicators, relative
from surge.market import FRAMES, UTC, iso

WEIGHTS = {'volume': 25, 'trend': 20, 'accumulation': 20, 'compression': 15, 'euler': 10, 'relative': 10}
SHORT = {'m15': 0.35, 'h1': 0.40, 'h4': 0.25}
RS_LOOKBACK = {'m5': 12, 'm15': 16, 'h1': 12, 'h4': 6, 'day': 7, 'week': 4, 'month': 3}
MIN_KRW_DAILY_VALUE = 500_000_000
MIN_SIGNAL_SCORE = 55
EULER_AVAILABLE = int(datetime(2026, 11, 30, tzinfo=UTC).timestamp())


def clip(value):
    return max(0.0, min(1.0, value))


def impact(value, offset, scale):
    return clip((value - offset) / scale) if value is not None else 0.0


def weighted(parts):
    return sum(part * weight for part, weight in parts)


@lru_cache(maxsize=8192)
def frame_features(name, bars):
    return indicators(bars, profile_depth=FRAMES[name].count - 1 if name in ('week', 'month') else 60)


def euler_similarity(bars, as_of):
    if len(bars) < 61 or as_of < EULER_AVAILABLE or any(bar.value == 0 for bar in bars[-61:]):
        return None
    rows = [{'candle_date_time_utc': iso(bar.t), 'trade_price': bar.close,
             'candle_acc_trade_price': bar.value} for bar in bars[-61:]]
    return euler_score(rows, datetime.fromtimestamp(as_of, UTC))['daily_score']


def features(name, view, btc):
    base = frame_features(name, tuple(view.bars))
    if base is None:
        return None
    return dict(base, btc_relative_strength=relative(view.bars, btc.bars, RS_LOOKBACK[name]) if btc else None)


def short_components(f):
    if not f:
        return dict.fromkeys(('volume', 'trend', 'accumulation', 'compression', 'relative'), 0.0)
    ema = f['ema']
    pattern = f['wyckoff'] or {}
    pdi, mdi = f['plus_di'], f['minus_di']
    bullish_di = pdi is not None and pdi > mdi and (f['adx'] or 0) >= 18
    vwap = f['vwap20']
    near_resistance = f['resistance20'] and 0 < f['resistance20'] / f['close'] - 1 <= .018
    atr_pct = f['atr'] / f['close'] if f['atr'] is not None else None
    width = f['bb_prior_width_percentile']
    return {
        'volume': impact(f['rvol20'], 1, 2),
        'trend': weighted(((bool(f['breakout20']), .30), (bool(near_resistance), .10),
                           (ema['20'] is not None and ema['5'] > ema['20'] and f['close'] > ema['20'], .16),
                           (bool(f['macd_hist_rising']) and f['macd_hist'] > 0, .17),
                           (bullish_di, .14), (bool(f['rsi_bullish_divergence']), .13))),
        'accumulation': weighted(((impact(f['cmf'], 0, .25), .30),
                                  (impact(f['obv_trend20'], 0, .35), .25),
                                  (vwap is not None and f['close'] > vwap, .15),
                                  (bool(pattern.get('absorption') and pattern.get('range_base')), .12),
                                  (bool(pattern.get('spring_reclaim')), .10),
                                  (bool(pattern.get('sign_of_strength')), .08))),
        'compression': weighted(((clip(1 - width / .50) if width is not None else 0, .65),
                                 (bool(f['bb_squeeze_release']), .20),
                                 (clip(1 - atr_pct / .035) if atr_pct is not None else 0, .15))),
        'relative': impact(f['btc_relative_strength'], 0, .07),
    }


def apply_weights(components, weights=WEIGHTS):
    if set(weights) != set(WEIGHTS) or sum(weights.values()) != 100 or min(weights.values()) < 0:
        raise ValueError('Surge weights must total 100 and cover the six components')
    points = {name: round(components[name] * w, 4) for name, w in weights.items()}
    return round(sum(points.values()), 2), points


def market_warning(meta):
    if meta is None:
        return None
    event = meta.get('market_event')
    if isinstance(event, dict):
        return bool(event.get('warning') or any((event.get('caution') or {}).values())
                    or meta.get('market_warning') == 'CAUTION')
    legacy = meta.get('market_warning')
    return legacy == 'CAUTION' if legacy in ('NONE', 'CAUTION') else None


def evaluate(market, views, btc_views, as_of, meta=None, ticker=None, errors=None, issues=(),
             verified_trade=None):
    metrics = {name: features(name, view, btc_views.get(name)) for name, view in views.items()}
    quality = {name: dict(view.quality, api_error=(errors or {}).get(name)) for name, view in views.items()}
    short = {name: short_components(metrics[name]) for name in SHORT}
    components = {key: weighted((short[name][key], w) for name, w in SHORT.items())
                  for key in short['h1']}
    euler = euler_similarity(views['day'].bars, as_of)
    components['euler'] = euler / 100 if euler is not None else 0.0
    # Fixed, candle-only ranking keeps historical replay and live signals comparable.
    # Verified trades accompany the score as an independent confirmation.
    score, points = apply_weights(components)
    h1, m15, day = (metrics[name] or {} for name in ('h1', 'm15', 'day'))
    week, month = (metrics[name] or {} for name in ('week', 'month'))
    baselines = [week.get('ema', {}).get('20'), month.get('ema', {}).get('5')]
    long_down = (all(x is not None for x in baselines)
                 and week['close'] < baselines[0] * .97 and month['close'] < baselines[1] * .97)
    liquidity = day.get('median_value20')
    h1_bars = views['h1'].bars
    day_move = h1_bars[-1].close / h1_bars[-25].close - 1 if len(h1_bars) >= 25 else None
    chase = ((day_move or 0) >= .10 or (h1.get('return_1') or 0) >= .05
             or (m15.get('return_1') or 0) >= .03)
    warning = market_warning(meta)
    reliable = not issues and all(not quality[name]['api_error'] and len(views[name].bars) >= minimum
                                  for name, minimum in {'h4': 41, 'h1': 41, 'm15': 41, 'day': 21}.items())
    long_ready = (len(views['week'].bars) >= 12 and len(views['month'].bars) >= 6
                  and not quality['week']['api_error'] and not quality['month']['api_error'])
    close = h1.get('close')
    resistances = [f.get('next_resistance') for f in (week, month)]
    nearest = min((r for r in resistances if r is not None and close is not None and r > close), default=None)
    long_term = {
        'weekly_observed_low': week.get('observed_low'), 'monthly_observed_low': month.get('observed_low'),
        'nearest_known_overhead': nearest, 'headroom_from_h1_close': nearest / close - 1 if nearest else None,
    }
    filters = {
        'long_trend': 'insufficient' if not long_ready else 'downtrend' if long_down else 'pass',
        'liquidity': 'insufficient' if liquidity is None else 'pass' if liquidity >= MIN_KRW_DAILY_VALUE else 'low',
        'market_warning': 'unknown' if warning is None else 'caution' if warning else 'pass',
        'chase': 'already_moved' if chase else 'pass' if day_move is not None else 'insufficient',
        'reliability': 'pass' if reliable else 'insufficient',
    }
    hard_pass = all(filters[n] == 'pass' for n in ('long_trend', 'liquidity', 'chase', 'reliability'))
    eligible = market != 'KRW-EUL' and hard_pass and filters['market_warning'] == 'pass'
    risks = [f'{name}:{status}' for name, status in filters.items() if status != 'pass']
    reasons = []
    for name in SHORT:
        f = metrics[name] or {}
        if (f.get('rvol20') or 0) >= 1.5:
            reasons.append(f'{name}:relative_volume')
        for key in ('breakout20', 'bb_squeeze_release', 'rsi_bullish_divergence'):
            if f.get(key):
                reasons.append(f'{name}:{key}')
        if (f.get('wyckoff') or {}).get('spring_reclaim'):
            reasons.append(f'{name}:spring_reclaim')
        if (f.get('btc_relative_strength') or 0) >= .02:
            reasons.append(f'{name}:btc_outperformance')
    trade = verified_trade or {'status': 'missing', 'reason': 'not_selected_for_trade_collection',
                               'cvd_base': None, 'cvd_krw': None, 'buy_value_share': None,
                               'buy_sell_value_ratio': None}
    if trade['status'] == 'verified' and trade['buy_value_share'] >= .58:
        reasons.append('h1:verified_trade_buy_pressure')
    spot = ticker or {}
    if trade['status'] != 'verified':
        risks.append('trade_flow:missing')
    if 'trade_price' not in spot:
        risks.append('ticker:missing')
    return {
        'market': market, 'name': (meta or {}).get('korean_name'), 'score': score,
        'points': points, 'components': components, 'euler_similarity': euler,
        'forecast': forecast_scores(metrics) if reliable else None,
        'signal_eligible': eligible, 'replay_eligible_without_warning': hard_pass and market != 'KRW-EUL',
        'signal': eligible and score >= MIN_SIGNAL_SCORE, 'filters': filters,
        'price': spot.get('trade_price'), 'ticker_timestamp_ms': spot.get('timestamp'),
        'last_closed_price': h1.get('close'), 'last_24h_closed_return': day_move,
        'market_event': (meta or {}).get('market_event'),
        'timeframes': metrics, 'long_term': long_term, 'data_quality': quality, 'aggregate_mismatches': list(issues),
        'trade_flow': trade, 'reasons': reasons, 'risks': risks,
        'missing': {'ticker': 'trade_price' not in spot, 'euler': euler is None,
                    'trade_flow': trade['status'] != 'verified',
                    'btc_relative_frames': [name for name, f in metrics.items() if not f or f['btc_relative_strength'] is None]},
    }
