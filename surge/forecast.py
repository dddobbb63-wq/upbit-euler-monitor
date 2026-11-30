"""Separate watch rankings for large intraday moves and closing direction."""

FORECAST_VERSION = 2
DAY_TARGETS = {'24h_10pct': .10, '24h_20pct': .20, '24h_30pct': .30, '24h_50pct': .50}
FORECAST_TARGETS = {'4h_5pct': 'surge_4h', '4h_net_up': 'net_up_4h',
                    **{key: key for key in DAY_TARGETS}}
REBOUND_HORIZONS = tuple(DAY_TARGETS)


def bounded(value):
    return max(0.0, min(1.0, value))


def forecast_scores(features, penalty=0):
    fast, hour, four = (features.get(frame) or {} for frame in ('m15', 'h1', 'h4'))
    required = (
        hour.get('atr'), hour.get('return_1'), hour.get('vwap20'), hour.get('cmf'),
        hour.get('rsi'), hour.get('rvol20'), fast.get('rvol20'), hour.get('btc_relative_strength'),
        hour.get('bb_prior_width_percentile'), four.get('ema', {}).get('20'),
    )
    if any(value is None for value in required) or not hour['atr']:
        return None

    atr_pct = hour['atr'] / hour['close']
    excess_volume = 0.4 * fast['rvol20'] + 0.6 * hour['rvol20']
    level = bounded((hour['close'] - hour['vwap20']) / (2 * hour['atr']) + .5)
    flow = bounded(.5 + hour['cmf'])
    leadership = bounded(.5 + hour['btc_relative_strength'] / .12)
    # Compare the latest move and turnover with their own baselines.
    impulse = bounded(.5 + hour['return_1'] / (3 * atr_pct))
    participation = bounded((excess_volume - 1) / 2)
    compression = 1 - hour['bb_prior_width_percentile']
    volatility = bounded(atr_pct / .035)
    surge = (.30 * volatility + .20 * participation + .16 * impulse + .14 * flow
             + .10 * leadership + .10 * compression)

    trend = bounded(.5 + (four['close'] / four['ema']['20'] - 1) / (8 * atr_pct))
    strength = bounded((hour['rsi'] - 30) / 40)
    direction = (.26 * trend + .24 * level + .18 * flow + .16 * leadership
                 + .10 * strength + .06 * impulse)
    # Larger objectives favor wider tradable ranges and abnormal participation.
    # Smaller objectives emphasize sustained direction and relative strength.
    four_atr = four.get('atr')
    day_scores = {}
    if four_atr is not None:
        tail_range = bounded((4 * atr_pct + 2 * four_atr / four['close']) / .35)
        breakout = .5 + .5 * bool(four.get('breakout20'))
        for name, goal in DAY_TARGETS.items():
            tail = bounded((goal - .10) / .40)
            base = (.4 * direction + .23 * leadership + .20 * flow + .17 * breakout)
            expansion = (.46 * tail_range + .23 * participation + .16 * breakout
                         + .10 * impulse + .05 * compression)
            day_scores[name] = round(max(0, 100 * ((1 - tail) * base + tail * expansion) - penalty), 2)
    return {
        'version': FORECAST_VERSION,
        'surge_4h': round(max(0, 100 * surge - penalty), 2),
        'net_up_4h': round(max(0, 100 * direction - penalty), 2),
        **day_scores,
        'h1_momentum': hour['return_1'],
    }


def watch_lists(rows, limit):
    eligible = [row for row in rows if row['signal_eligible'] and row['forecast']]
    return {
        name: [
            {'market': row['market'], 'score': row['forecast'][name],
             'surge_score': row['score'], 'price': row['price']}
            for row in sorted((r for r in eligible if name in r['forecast']),
                              key=lambda r: (-r['forecast'][name], r['market']))[:limit]
        ]
        for name in FORECAST_TARGETS.values()
    }


def reversal_setup(views, features):
    """Rank established drawdown setups with a base and independent short-term recovery."""
    weeks, months, days = (views[name].bars for name in ('week', 'month', 'day'))
    hour, fast = (features.get(name) or {} for name in ('h1', 'm15'))
    close = hour.get('close')
    if len(weeks) < 20 or len(months) < 6 or len(days) < 31 or not close:
        return None
    peak = max(c.high for c in weeks[-52:-8])
    month_peak = max(c.high for c in months[-12:-2])
    drawdown = 1 - close / peak
    monthly_drawdown = 1 - close / month_peak
    if drawdown < .30 or monthly_drawdown < .25:
        return None

    recent = days[-10:]
    prior_low = min(c.low for c in days[-30:-10])
    recent_low = min(c.low for c in recent)
    base_range = max(c.high for c in recent) / recent_low - 1
    if recent_low < prior_low * .98 or base_range > .25 or close / recent_low > 1.15:
        return None

    vwap = hour.get('vwap20')
    reclaim = bool(vwap and close > vwap and (hour.get('return_1') or 0) > 0)
    pressure = (hour.get('cmf') or 0) >= .05
    momentum = bool(hour.get('macd_hist_rising') and (hour.get('macd_hist') or 0) > 0)
    volume = max(hour.get('rvol20') or 0, fast.get('rvol20') or 0)
    leadership = (hour.get('btc_relative_strength') or 0) > 0
    confirmations = [name for name, flag in (
        ('vwap_reclaim', reclaim), ('buying_pressure', pressure), ('macd_recovery', momentum),
        ('relative_volume', volume >= 1.3), ('btc_outperformance', leadership),
    ) if flag]
    if not reclaim or len(confirmations) < 3:
        return None
    points = 100 * (.32 * bounded((drawdown - .3) / .50) + .23 * (1 - base_range / .25)
                    + .25 * len(confirmations) / 5 + .20 * bounded((volume - 1) / 2))
    return {'version': FORECAST_VERSION, 'score': round(points, 2), 'weekly_peak_drawdown': round(drawdown, 4),
            'monthly_peak_drawdown': round(monthly_drawdown, 4), 'base_range': round(base_range, 4),
            'confirmations': confirmations}


def reversal_watch(rows, limit):
    eligible = [row for row in rows if row['signal_eligible'] and row.get('reversal')]
    return [
        {'market': row['market'], **row['reversal'], 'risk_score': row['risk_score']}
        for row in sorted(eligible, key=lambda r: (-r['reversal']['score'], r['market']))[:limit]
    ]
