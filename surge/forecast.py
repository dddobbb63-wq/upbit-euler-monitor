"""Separate watch rankings for large intraday moves and closing direction."""

FORECAST_VERSION = 1
FORECAST_TARGETS = {'4h_5pct': 'surge_4h', '4h_net_up': 'net_up_4h'}


def bounded(value):
    return max(0.0, min(1.0, value))


def forecast_scores(features):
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
    return {
        'version': FORECAST_VERSION,
        'surge_4h': round(100 * surge, 2),
        'net_up_4h': round(100 * direction, 2),
        'h1_momentum': hour['return_1'],
    }


def watch_lists(rows, limit):
    eligible = [row for row in rows if row['signal_eligible'] and row['forecast']]
    return {
        name: [
            {'market': row['market'], 'score': row['forecast'][name],
             'surge_score': row['score'], 'price': row['price']}
            for row in sorted(eligible, key=lambda r: (-r['forecast'][name], r['market']))[:limit]
        ]
        for name in FORECAST_TARGETS.values()
    }
