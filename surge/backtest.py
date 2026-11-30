"""Chronological, friction-adjusted replay and point-in-time signal evaluation."""

from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
import json
import math
from statistics import mean

from surge.ingest import BASE_FRAMES, RESOLUTION_PAIRS, collect_frames, subframe_mismatches
from surge.market import FRAMES, UTC, iso, utc, window
from surge.scoring import MIN_SIGNAL_SCORE, WEIGHTS, apply_weights, evaluate

TARGETS = {'1h_3pct': (1, .03), '4h_5pct': (4, .05), '12h_10pct': (12, .10),
           '24h_20pct': (24, .20), '24h_50pct': (24, .50)}
FEE = .0005
SLIPPAGE = .001
K = 3
REPLAY_DELAY = 1800
HOUR = 3600
STEP = 900
DAY = 86400
VARIANTS = {
    'baseline': WEIGHTS,
    'earlier_compression': dict(WEIGHTS, volume=22, trend=18, compression=20),
    'stronger_trend': dict(WEIGHTS, volume=22, trend=25, compression=13),
}


@dataclass(slots=True)
class Signal:
    t: int
    market: str
    components: dict
    eligible: bool
    entry: int


@dataclass(slots=True)
class Outcome:
    entry: int
    exit: int
    entry_price: float
    net_return: float
    hit: bool


class History:
    def __init__(self, store, market, start, end):
        self.frames = {}
        for name in BASE_FRAMES:
            f = FRAMES[name]
            bars = store.bars(market, name, f.shift(f.floor(start), -f.count), end)
            self.frames[name] = ([bar.t for bar in bars], bars, store.ranges(market, name))
        self.mismatches = {}
        for parent, child, slots in RESOLUTION_PAIRS:
            frame = FRAMES[parent]
            _, parent_bars, parent_ranges = self.frames[parent]
            _, child_bars, child_ranges = self.frames[child]
            self.mismatches[parent] = dict(subframe_mismatches(
                parent, child, parent_bars, child_bars, parent_ranges, child_ranges,
                frame.shift(frame.floor(start), -slots), end,
            ))
        self.labels = {bar.t: bar for bar in self.frames['m15'][1]
                       if FRAMES['h1'].floor(bar.t) not in self.mismatches['h1']}

    def issues(self, t):
        return [
            start for parent, _, slots in RESOLUTION_PAIRS
            for start in range(FRAMES[parent].floor(t) - slots * FRAMES[parent].seconds,
                               FRAMES[parent].floor(t), FRAMES[parent].seconds)
            if start in self.mismatches[parent]
        ]

    def views(self, t):
        result = {}
        for name, (times, bars, ranges) in self.frames.items():
            f = FRAMES[name]
            right = f.floor(t)
            left = f.shift(right, -f.count)
            result[name] = window(f, t, bars[bisect_left(times, left):bisect_left(times, right)], ranges)
        return result


def net_return(entry, exit):
    return exit * (1 - SLIPPAGE) * (1 - FEE) / (entry * (1 + SLIPPAGE) * (1 + FEE)) - 1


def outcome(bars, signal, hours, target):
    end = signal.t + hours * HOUR
    if signal.entry >= end:
        return None
    row = bars.get(signal.entry)
    if row is None:
        return None
    entry = row.open
    # The event threshold is the stated raw price move. Net returns include round-trip costs.
    for t in range(signal.entry, end, STEP):
        bar = bars.get(t)
        if bar is None:
            return None
        if bar.high >= entry * (1 + target):
            return Outcome(signal.entry, t + STEP, entry, net_return(entry, entry * (1 + target)), True)
    return Outcome(signal.entry, end, entry, net_return(entry, bar.close), False)


def max_drawdown(picks, labels, hours):
    """Equal sleeves, at most K simultaneous picks, with 15-minute closing marks."""
    queue = defaultdict(list)
    for signal, result in picks:
        if signal.entry < signal.t + hours * HOUR and signal.entry in labels.get(signal.market, {}):
            queue[signal.entry].append((signal, result))
    if not queue:
        return None, 0
    start = min(queue)
    end = max(signal.t + hours * HOUR for intents in queue.values() for signal, _ in intents)
    sleeves = [[1 / K, None] for _ in range(K)]
    peak, drawdown, executed = 1.0, 0.0, 0
    for t in range(start, end + STEP, STEP):
        for sleeve in sleeves:
            active = sleeve[1]
            if active and active[1].exit == t:
                sleeve[0] *= 1 + active[1].net_return
                sleeve[1] = None
        equity = 0.0
        for cash, active in sleeves:
            if active:
                signal, result = active
                mark = labels[signal.market][t - STEP].close
                equity += cash * (1 + net_return(result.entry_price, mark))
            else:
                equity += cash
        peak = max(peak, equity)
        drawdown = max(drawdown, 1 - equity / peak)
        active_markets = {active[0].market for _, active in sleeves if active}
        for signal, result in queue[t]:
            if signal.market in active_markets:
                continue
            sleeve = next((s for s in sleeves if s[1] is None), None)
            if sleeve is None:
                break
            # Entry is selected without knowing whether its future path is observed.
            # Report no drawdown if a position would have an unobservable mark or exit.
            if result is None:
                return None, None
            sleeve[1] = (signal, result)
            active_markets.add(signal.market)
            executed += 1
    return drawdown, executed


def metrics(signals, results, labels, weights, *, hours=1, with_portfolio=True, threshold=None):
    ranked = defaultdict(list)
    for signal in signals:
        if signal.eligible:
            score = apply_weights(signal.components, weights)[0]
            if threshold is None or score >= threshold:
                ranked[signal.t].append((score, signal))
    intents, picks = [], []
    for group in ranked.values():
        for _, signal in sorted(group, key=lambda item: (-item[0], item[1].market))[:K]:
            result = results.get((signal.t, signal.market))
            intents.append((signal, result))
            if result:
                picks.append((signal, result))
    tp = sum(result.hit for _, result in picks)
    fp = len(picks) - tp
    positives = sum(res.hit for res in results.values())
    negatives = len(results) - positives
    lead = [(r.exit - s.t) / 60 for s, r in picks if r.hit]
    mdd, executions = max_drawdown(intents, labels, hours) if with_portfolio else (None, None)
    return {
        'precision_at_k': tp / len(picks) if picks else None,
        'recall': tp / positives if positives else None,
        'false_positive_rate': fp / negatives if negatives else None,
        'false_discovery_rate': fp / len(picks) if picks else None,
        'max_drawdown': mdd, 'portfolio_entries': executions,
        'mean_net_return': mean(r.net_return for _, r in picks) if picks else None,
        'mean_lead_minutes_upper_bound': mean(lead) if lead else None,
        'signals_issued': len(intents), 'unlabelled_signals': len(intents) - len(picks),
        'labelled_signals': len(picks), 'opportunities': len(signals),
        'labelled_opportunities': len(results), 'positives': positives, 'negatives': negatives,
        'true_positives': tp, 'false_positives': fp,
    }


def replay_signals(histories, start, end):
    signals = []
    for t in range(start, end, HOUR):
        btc = histories['KRW-BTC'].views(t)
        for market, data in histories.items():
            if market in ('KRW-BTC', 'KRW-EUL'):
                continue
            row = evaluate(market, data.views(t), btc, t, issues=data.issues(t))
            signals.append(Signal(t, market, row['components'],
                                  row['replay_eligible_without_warning'], t + REPLAY_DELAY))
    return signals


def archived_signals(store, start, end):
    signals = []
    for t, payload in store.db.execute(
        'SELECT as_of, payload FROM scores WHERE as_of>=? AND as_of<? ORDER BY as_of, market',
        (start, end),
    ):
        row = json.loads(payload)
        if not row.get('available_at_utc') or row['market'] == 'KRW-EUL':
            continue
        available = utc(row['available_at_utc']).timestamp()
        entry = max(t, math.ceil(available / STEP) * STEP)
        signals.append(Signal(t, row['market'], row['components'], row['signal_eligible'], entry))
    return signals


def summarize(signals, labels, start, end, *, mode, markets, collection_errors=None):
    boundaries = [start, start + (end - start) * 3 // (5 * HOUR) * HOUR,
                  start + (end - start) * 4 // (5 * HOUR) * HOUR, end]
    partitions = {
        name: (a, b, [s for s in signals if a <= s.t < b - DAY])
        for name, a, b in zip(('development', 'validation', 'holdout'), boundaries, boundaries[1:])
    }

    def label(group, hours, target):
        return {(s.t, s.market): result for s in group
                if (result := outcome(labels.get(s.market, {}), s, hours, target)) is not None}

    # Choose among three predetermined options on validation only, with minimum support.
    validation = partitions['validation'][2]
    validation_labels = label(validation, *TARGETS['4h_5pct'])
    comparison = {name: metrics(validation, validation_labels, labels, weights, with_portfolio=False)
                  for name, weights in VARIANTS.items()}
    baseline = comparison['baseline']
    selected = 'baseline'
    if baseline['labelled_signals'] >= 30 and baseline['positives'] >= 20 and baseline['true_positives'] >= 10:
        for name, result in comparison.items():
            if (result['labelled_signals'] >= 30 and result['recall'] >= .8 * baseline['recall']
                    and result['precision_at_k'] > comparison[selected]['precision_at_k'] * 1.1 + .001):
                selected = name
    report = {}
    for name, (a, b, group) in partitions.items():
        target_metrics = {}
        for target, parameters in TARGETS.items():
            results = label(group, *parameters)
            target_metrics[target] = {
                variant: {
                    'ranking': metrics(group, results, labels, VARIANTS[variant], hours=parameters[0]),
                    'threshold_alerts': metrics(group, results, labels, VARIANTS[variant],
                                                hours=parameters[0], threshold=MIN_SIGNAL_SCORE),
                }
                for variant in dict.fromkeys(('baseline', selected))
            }
        report[name] = {'start_utc': iso(a), 'end_utc': iso(b), 'targets': target_metrics}
    # A provisional cohort cannot justify updating the production weights.
    status = 'insufficient_data'
    holdout = report['holdout']['targets']['4h_5pct']['baseline']['ranking']
    pivot_hours = len({s.t for s in partitions['holdout'][2]})
    if (holdout['labelled_opportunities'] >= 100 and holdout['positives'] >= 20
            and len({s.t for s in signals}) >= .8 * (end - start) / HOUR):
        status = 'point_in_time' if mode == 'archived' else 'exploratory'
    return {
        'schema_version': '2.0', 'status': status, 'mode': mode,
        'generated_at_utc': datetime.now(UTC).isoformat(), 'start_utc': iso(start), 'end_utc': iso(end),
        'scheduled_hours': (end - start) // HOUR, 'observed_signal_hours': len({s.t for s in signals}),
        'holdout_observed_hours': pivot_hours, 'market_count': len(markets), 'markets': sorted(markets),
        'selection': {'objective': 'validation precision@K for 4h / +5%',
                      'variant': selected, 'candidate_weights': VARIANTS[selected],
                      'production_weights': WEIGHTS, 'validation_comparison': comparison},
        'configuration': {'k': K, 'score_threshold': MIN_SIGNAL_SCORE, 'fee_per_side': FEE,
                          'slippage_per_side': SLIPPAGE, 'replay_entry_delay_minutes': REPLAY_DELAY // 60,
                          'purge_hours_per_split': 24},
        'historical_warning_available': mode == 'archived',
        'survivorship': ('observed hourly market universe including subsequently delisted markets'
                         if mode == 'archived' else 'unverified: explicit current-market sample, cannot cover delistings'),
        'target_price_basis': 'next executable m15 open; earliest target hit uses OHLC high',
        'rankings': 'top K eligible per hour; threshold_alerts additionally require the production score threshold',
        'portfolio': ('K fixed sleeves, no overlapping positions in a market, m15 closing marks; '
                      'drawdown unavailable if an opened position has an unobserved path or exit'),
        'forecast_unit': 'one market-hour per target; repeated opportunities can refer to the same surge',
        'excluded_labels': 'missing entry or intervening m15 candles; no negative imputation',
        'collection_errors': collection_errors or {}, 'splits': report,
    }


def run(store, end, days, *, markets=(), client=None):
    start = end - days * DAY
    if markets:
        cohort = set(markets) | {'KRW-BTC'}
        errors = (collect_frames(client, store, end, [(m, f) for m in sorted(cohort) for f in BASE_FRAMES], start)
                  if client is not None else {})
        histories = {m: History(store, m, start, end) for m in sorted(cohort)}
        signals = replay_signals(histories, start, end)
        labels = {m: data.labels for m, data in histories.items()}
    else:
        errors = {}
        signals = archived_signals(store, start, end)
        labels = {m: {b.t: b for b in store.bars(m, 'm15', start, end)} for m in {s.market for s in signals}}
    return summarize(signals, labels, start, end, mode='retrospective' if markets else 'archived',
                     markets=labels, collection_errors=errors)
