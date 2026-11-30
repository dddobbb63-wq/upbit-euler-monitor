"""Chronological, friction-adjusted replay and point-in-time signal evaluation."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
import json
import math
from random import Random
from statistics import mean

from surge.forecast import DAY_TARGETS, FORECAST_TARGETS, FORECAST_VERSION, REBOUND_HORIZONS
from surge.ingest import BASE_FRAMES, RESOLUTION_PAIRS, collect_frames, subframe_mismatches
from surge.market import FRAMES, UTC, iso, utc, window
from surge.scoring import MIN_SIGNAL_SCORE, WEIGHTS, apply_weights, evaluate

TARGETS = {'1h_3pct': (1, .03), '4h_5pct': (4, .05), '12h_10pct': (12, .10),
           **{key: (24, value) for key, value in DAY_TARGETS.items()}, '4h_net_up': (4, None)}
REPORT_VERSION = '2.2'
RANDOM_SEED = 42027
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
    forecast: dict | None = None
    issued: bool | None = None
    score: float | None = None
    published_at: float | None = None
    publication_source: str | None = None
    reversal: dict | None = None
    risk_penalty: float = 0

    @property
    def publication_time(self):
        return self.t if self.published_at is None else self.published_at

    def end_of_horizon(self, hours):
        return int((self.publication_time + hours * HOUR) // STEP) * STEP


def first_open_after(publication_time):
    return (math.floor(publication_time / STEP) + 1) * STEP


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
        self.labels = verified_label_bars(self.frames['m15'][1], self.mismatches['h1'])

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


def verified_label_bars(candles, mismatches):
    return {bar.t: bar for bar in candles if FRAMES['h1'].floor(bar.t) not in mismatches}


def archived_label_bars(store, market, start, end):
    candles = store.bars(market, 'm15', start, end)
    mismatches = dict(subframe_mismatches(
        'h1', 'm15', store.bars(market, 'h1', start, end), candles,
        store.ranges(market, 'h1'), store.ranges(market, 'm15'), start, end,
    ))
    return verified_label_bars(candles, mismatches)


def net_return(entry, exit):
    return exit * (1 - SLIPPAGE) * (1 - FEE) / (entry * (1 + SLIPPAGE) * (1 + FEE)) - 1


def outcome(bars, signal, hours, target):
    end = signal.end_of_horizon(hours)
    if signal.entry < first_open_after(signal.publication_time) or signal.entry >= end:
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
        if target is not None and bar.high >= entry * (1 + target):
            return Outcome(signal.entry, t + STEP, entry, net_return(entry, entry * (1 + target)), True)
    result = net_return(entry, bar.close)
    return Outcome(signal.entry, end, entry, result, target is None and result > 0)


def max_drawdown(picks, labels, hours):
    """Equal sleeves, at most K simultaneous picks, with 15-minute closing marks."""
    queue = defaultdict(list)
    for signal, result in picks:
        if (first_open_after(signal.publication_time) <= signal.entry < signal.end_of_horizon(hours)
                and signal.entry in labels.get(signal.market, {})):
            queue[signal.entry].append((signal, result))
    if not queue:
        return None, 0
    start = min(queue)
    end = max(signal.end_of_horizon(hours) for intents in queue.values() for signal, _ in intents)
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


def select(signals, score, limit, qualifies):
    ranked = defaultdict(list)
    for signal in signals:
        if signal.eligible and qualifies(signal):
            ranked[signal.t].append((score(signal), signal))
    return [
        signal for group in ranked.values()
        for _, signal in sorted(group, key=lambda item: (-item[0], item[1].market))[:limit]
    ]


def metrics_for_selection(signals, selected, results, labels, *, limit, hours,
                          with_portfolio=True, report_lead=True):
    intents = [(s, results.get((s.t, s.market))) for s in selected]
    picks = [(s, r) for s, r in intents if r is not None]
    tp = sum(result.hit for _, result in picks)
    fp = len(picks) - tp
    positives = sum(res.hit for res in results.values())
    negatives = len(results) - positives
    eligible = [results[(s.t, s.market)] for s in signals if s.eligible and (s.t, s.market) in results]
    eligible_positives = sum(res.hit for res in eligible)
    lead = [(r.exit - s.publication_time) / 60 for s, r in picks if r.hit] if report_lead else []
    mdd, executions = max_drawdown(intents, labels, hours) if with_portfolio else (None, None)
    precision = tp / len(picks) if picks else None
    return {
        'precision': precision, 'precision_at_k': precision if limit is not None else None,
        'recall': tp / positives if positives else None,
        'false_positive_rate': fp / negatives if negatives else None,
        'false_discovery_rate': fp / len(picks) if picks else None,
        'base_rate': positives / len(results) if results else None,
        'eligible_base_rate': eligible_positives / len(eligible) if eligible else None,
        'eligible_labelled_opportunities': len(eligible), 'eligible_positives': eligible_positives,
        'max_drawdown': mdd, 'portfolio_entries': executions,
        'mean_net_return': mean(r.net_return for _, r in picks) if picks else None,
        'mean_lead_minutes_upper_bound': mean(lead) if lead else None,
        'signals_issued': len(intents), 'unlabelled_signals': len(intents) - len(picks),
        'labelled_signals': len(picks), 'opportunities': len(signals),
        'labelled_opportunities': len(results), 'positives': positives, 'negatives': negatives,
        'true_positives': tp, 'false_positives': fp,
    }


def baseline_score(signal):
    return signal.score if signal.score is not None else round(max(0, apply_weights(signal.components)[0] - signal.risk_penalty), 2)


def metrics(signals, results, labels, weights, *, hours=1, with_portfolio=True, threshold=None,
            recorded=False, report_lead=True):
    def score(signal):
        return baseline_score(signal) if weights == WEIGHTS else apply_weights(signal.components, weights)[0]

    def qualifies(signal):
        if recorded and signal.issued is not None:
            return signal.issued
        return threshold is None or score(signal) >= threshold

    # The live threshold emits every qualifying alert; only the ranking has a top-K cap.
    limit = K if threshold is None and not recorded else None
    selected = select(signals, score, limit, qualifies)
    return metrics_for_selection(signals, selected, results, labels, limit=limit, hours=hours,
                                 with_portfolio=with_portfolio, report_lead=report_lead)


def paired_precision_interval(baseline, candidate, results):
    """Resample UTC days jointly to retain intraday dependence and a shared horizon."""
    daily = defaultdict(lambda: [0, 0, 0, 0])
    for offset, forecasts in enumerate((baseline, candidate)):
        for signal in forecasts:
            result = results.get((signal.t, signal.market))
            counts = daily[signal.t // DAY]
            if result is not None:
                counts[offset * 2] += result.hit
                counts[offset * 2 + 1] += 1
    blocks = list(daily.values())
    if len(blocks) < 10 or any(sum(row[i] for row in blocks) < 30 for i in (1, 3)):
        return None
    random = Random(41029)
    changes = []
    for _ in range(1000):
        draws = random.choices(blocks, k=len(blocks))
        hits_a, count_a, hits_b, count_b = map(sum, zip(*draws))
        if count_a and count_b:
            changes.append(hits_b / count_b - hits_a / count_a)
    changes.sort()
    return [changes[int((len(changes) - 1) * q)] for q in (.025, .975)] if changes else None


def random_control(candidates, selected, results):
    """Match the publication cohorts and number of choices before looking at outcomes."""
    budget = Counter(s.t for s in selected)
    pools = defaultdict(list)
    for signal in candidates:
        if signal.t in budget:
            pools[signal.t].append(signal)
    rng = Random(RANDOM_SEED)
    sample, expected_hits, expected_labelled = [], 0.0, 0.0
    for t, group in sorted(pools.items()):
        slots = min(budget[t], len(group))
        pool = sorted(group, key=lambda s: s.market)
        sample.extend(rng.sample(pool, slots))
        outcomes = [results.get((s.t, s.market)) for s in pool]
        fraction = slots / len(pool)
        expected_labelled += fraction * sum(item is not None for item in outcomes)
        expected_hits += fraction * sum(item is not None and item.hit for item in outcomes)
    return sample, {
        'seed': RANDOM_SEED, 'expected_hits': expected_hits, 'expected_labelled': expected_labelled,
        'expected_precision': expected_hits / expected_labelled if expected_labelled else None,
    }


def forecast_comparison(group, results, labels, target, hours):
    column = FORECAST_TARGETS[target]
    candidates = [s for s in group if s.eligible and s.forecast
                  and s.forecast.get('version') == FORECAST_VERSION and column in s.forecast]
    matching = {(s.t, s.market): results[(s.t, s.market)] for s in candidates if (s.t, s.market) in results}
    rankings = {
        'surge_score': select(candidates, baseline_score, K, lambda s: True),
        'h1_momentum': select(candidates, lambda s: s.forecast['h1_momentum'], K, lambda s: True),
        'objective_rank': select(candidates, lambda s: s.forecast[column], K, lambda s: True),
    }
    rankings['uniform_random'], random = random_control(candidates, rankings['objective_rank'], matching)
    comparisons = {
        name: metrics_for_selection(candidates, ranked, matching, labels, limit=K, hours=hours,
                                    report_lead=target != '4h_net_up')
        for name, ranked in rankings.items()
    }
    baseline = comparisons['surge_score']['precision_at_k']
    measured = comparisons['objective_rank']['precision_at_k']
    expected = random['expected_precision']
    return {
        'status': 'experimental_ranking', 'feature_version': FORECAST_VERSION,
        'rankings': comparisons, 'random_expectation': random,
        'precision_delta_vs_surge_score': measured - baseline if measured is not None and baseline is not None else None,
        'precision_delta_vs_random_expected': measured - expected if measured is not None and expected is not None else None,
        'precision_delta_95pct_day_bootstrap': paired_precision_interval(
            rankings['surge_score'], rankings['objective_rank'], matching),
    }


def reversal_comparison(group, results, labels, hours):
    selected = select(group, lambda s: s.reversal['score'], K,
                      lambda s: bool(s.reversal and s.reversal.get('version') == FORECAST_VERSION))
    eligible = [s for s in group if s.eligible]
    sample, random = random_control(eligible, selected, results)
    comparison_hours = {s.t for s in selected}
    matching = {key: value for key, value in results.items() if key[0] in comparison_hours}
    cohort = [s for s in group if s.t in comparison_hours]
    ranked = metrics_for_selection(cohort, selected, matching, labels, limit=K, hours=hours)
    expected, observed = random['expected_precision'], ranked['precision_at_k']
    return {'ranking': ranked, 'uniform_random': metrics_for_selection(cohort, sample, matching, labels,
                                                                       limit=K, hours=hours),
            'random_expectation': random,
            'precision_delta_vs_random_expected': observed - expected if observed is not None and expected is not None else None}


def replay_signals(histories, start, end):
    signals = []
    for t in range(start, end, HOUR):
        btc = histories['KRW-BTC'].views(t)
        for market, data in histories.items():
            if market in ('KRW-BTC', 'KRW-EUL'):
                continue
            row = evaluate(market, data.views(t), btc, t, issues=data.issues(t))
            publication = t + REPLAY_DELAY
            signals.append(Signal(t, market, row['components'], row['replay_eligible_without_warning'],
                                  first_open_after(publication), forecast=row['forecast'], score=row['score'],
                                  published_at=publication, reversal=row['reversal'], risk_penalty=row['risk_penalty']))
    return signals


def archived_signals(store, start, end):
    signals = []
    publications = store.db.execute(
        'SELECT s.as_of, s.payload, p.published_at, p.source '
        'FROM scores s JOIN publications p ON s.as_of=p.as_of '
        'WHERE s.as_of>=? AND s.as_of<? ORDER BY s.as_of, s.market',
        (start, end),
    )
    for t, payload, published_at, source in publications:
        row = json.loads(payload)
        if row['market'] == 'KRW-EUL':
            continue
        publication = utc(published_at).timestamp()
        if not t <= publication < end:
            continue
        signals.append(Signal(t, row['market'], row['components'], row['signal_eligible'],
                              first_open_after(publication), forecast=row.get('forecast'), issued=row.get('signal'),
                              score=row.get('score'), published_at=publication, publication_source=source,
                              reversal=row.get('reversal'), risk_penalty=row.get('risk_penalty', 0)))
    return signals


def summarize(signals, labels, start, end, *, mode, markets, collection_errors=None):
    boundaries = [start, start + (end - start) * 3 // (5 * HOUR) * HOUR,
                  start + (end - start) * 4 // (5 * HOUR) * HOUR, end]
    partitions = {
        name: (a, b, [s for s in signals if a <= s.t < b - DAY and s.publication_time + DAY <= b])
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
                    'ranking': metrics(group, results, labels, VARIANTS[variant], hours=parameters[0],
                                       report_lead=target != '4h_net_up'),
                    'threshold_alerts': metrics(group, results, labels, VARIANTS[variant],
                                                hours=parameters[0], threshold=MIN_SIGNAL_SCORE,
                                                recorded=mode == 'archived' and variant == 'baseline',
                                                report_lead=target != '4h_net_up'),
                }
                for variant in dict.fromkeys(('baseline', selected))
            }
            if target in FORECAST_TARGETS:
                target_metrics[target]['forecast_comparison'] = forecast_comparison(
                    group, results, labels, target, parameters[0])
            if target in REBOUND_HORIZONS:
                target_metrics[target]['reversal_comparison'] = reversal_comparison(
                    group, results, labels, parameters[0])
        report[name] = {'start_utc': iso(a), 'end_utc': iso(b), 'targets': target_metrics}
    # A provisional cohort cannot justify updating the production weights.
    status = 'insufficient_data'
    holdout = report['holdout']['targets']['4h_5pct']['baseline']['ranking']
    pivot_hours = len({s.t for s in partitions['holdout'][2]})
    if (holdout['labelled_opportunities'] >= 100 and holdout['positives'] >= 20
            and len({s.t for s in signals}) >= .8 * (end - start) / HOUR):
        status = 'point_in_time' if mode == 'archived' else 'exploratory'
    return {
        'schema_version': REPORT_VERSION, 'status': status, 'mode': mode,
        'generated_at_utc': datetime.now(UTC).isoformat(), 'start_utc': iso(start), 'end_utc': iso(end),
        'scheduled_hours': (end - start) // HOUR, 'observed_signal_hours': len({s.t for s in signals}),
        'holdout_observed_hours': pivot_hours, 'market_count': len(markets), 'markets': sorted(markets),
        'selection': {'objective': 'validation precision@K for 4h / +5%',
                      'variant': selected, 'candidate_weights': VARIANTS[selected],
                      'production_weights': WEIGHTS, 'validation_comparison': comparison},
        'configuration': {'k': K, 'score_threshold': MIN_SIGNAL_SCORE, 'fee_per_side': FEE,
                          'slippage_per_side': SLIPPAGE, 'replay_entry_delay_minutes': REPLAY_DELAY // 60,
                          'purge_hours_per_split': 24},
        'publication_basis': 'confirmed remote acknowledgement' if mode == 'archived' else 'simulated UTC publication',
        'publication_sources': dict(Counter(source for _, source in {
            (s.t, s.publication_source) for s in signals if s.publication_source
        })),
        'historical_warning_available': mode == 'archived',
        'survivorship': ('observed hourly market universe including subsequently delisted markets'
                         if mode == 'archived' else 'unverified: explicit current-market sample, cannot cover delistings'),
        'target_price_basis': ('First m15 open strictly after publication. Only fully closed candles '
                               'within the publication horizon can supply a high or closing price.'),
        'rankings': ('top K eligible per hour; threshold_alerts counts every production alert; '
                     'forecast_comparison compares the same eligible subset at K'),
        'alert_precision_key': 'precision',
        'forecast_method': ('fixed before this replay; no parameters selected from holdout; '
                            'UTC-day paired bootstrap intervals are descriptive'),
        'portfolio': ('K fixed sleeves, no overlapping positions in a market, m15 closing marks; '
                      'drawdown unavailable if an opened position has an unobserved path or exit'),
        'forecast_unit': 'one market-hour per target; repeated opportunities can refer to the same surge',
        'excluded_labels': 'missing entry or intervening m15 candles; no negative imputation',
        'collection_errors': collection_errors or {}, 'splits': report,
    }


def retrospective_inputs(store, start, end, markets, client=None):
    cohort = set(markets) | {'KRW-BTC'}
    errors = (collect_frames(client, store, end, [(m, f) for m in sorted(cohort) for f in BASE_FRAMES], start)
              if client is not None else {})
    histories = {m: History(store, m, start, end) for m in sorted(cohort)}
    return replay_signals(histories, start, end), {m: h.labels for m, h in histories.items()}, errors


def run_stages(store, end, days, markets, sizes, client=None):
    start = end - days * DAY
    ordered = [m for m in dict.fromkeys(markets) if m not in ('KRW-BTC', 'KRW-EUL')]
    if not sizes or sorted(set(sizes)) != list(sizes) or sizes[0] < 1 or sizes[-1] != len(ordered):
        raise ValueError('Stage sizes must be increasing and end at the number of distinct analysis markets')
    signals, labels, errors = retrospective_inputs(store, start, end, ordered, client)
    stages = []
    for size in sizes:
        cohort = set(ordered[:size])
        symbols = cohort | {'KRW-BTC'}
        report = summarize([s for s in signals if s.market in cohort],
                           {m: labels[m] for m in sorted(symbols)}, start, end, mode='retrospective',
                           markets=symbols, collection_errors={m: e for m, e in errors.items() if m in symbols})
        stages.append({'analysis_market_count': size, 'report': report})
    return stages


def run(store, end, days, *, markets=(), client=None):
    start = end - days * DAY
    if markets:
        signals, labels, errors = retrospective_inputs(store, start, end, markets, client)
        return summarize(signals, labels, start, end, mode='retrospective', markets=labels, collection_errors=errors)
    signals = archived_signals(store, start, end)
    labels = {m: archived_label_bars(store, m, start, end) for m in {s.market for s in signals}}
    report = summarize(signals, labels, start, end, mode='archived', markets=labels)
    report['unacknowledged_score_hours'] = store.db.execute(
        'SELECT COUNT(DISTINCT as_of) FROM scores WHERE as_of>=? AND as_of<? '
        'AND NOT EXISTS (SELECT 1 FROM publications WHERE publications.as_of=scores.as_of)',
        (start, end),
    ).fetchone()[0]
    return report
