"""Incremental candle collection and verified hourly trade flow."""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import math
import time

from surge.market import Blocked, TransientFetch, FRAMES, UTC, fetch_frame, iso

BASE_FRAMES = tuple(name for name in FRAMES if name != 'm5')


def collect_frames(client, store, as_of, tasks, history_start=None, workers=12, recovery_budget=24, recovery_seconds=60):
    """Collect a frame once per market, reusing proven ranges in the local archive."""
    requests = []
    for market, name in tasks:
        frame = FRAMES[name]
        end = frame.floor(as_of)
        lookback = frame.floor(history_start) if history_start is not None else end
        start = frame.shift(lookback, -frame.count)
        requests.append((market, name, end, start, store.ranges(market, name)))

    def fetch(request):
        pages = []
        error = None
        try:
            for page in fetch_frame(client, *request):
                pages.append(page)
        except (OSError, RuntimeError, ValueError, KeyError) as exc:
            error = exc
        return request[:2], pages, error

    errors = {}
    recovery = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for (market, name), pages, error in pool.map(fetch, requests):
            for bars, coverage in pages:
                store.save_page(market, name, bars, coverage)
            if isinstance(error, Blocked):
                raise error
            if error is not None:
                errors.setdefault(market, {})[name] = str(error)
                if isinstance(error, TransientFetch):
                    recovery.append((market, name))
    # Resume only unproven intervals, once, using the original rate-limited client.
    # Prefer recent intraday frames; no extra pass for restrictions, 429 exhaustion,
    # malformed data or known no-trade intervals.
    priority = {'h1': 0, 'm15': 1, 'h4': 2, 'm5': 3, 'day': 4, 'week': 5, 'month': 6}
    recovered = 0
    selected = sorted(set(recovery), key=lambda x: (priority[x[1]], x[0]))[:max(0, min(24, recovery_budget))]
    started = time.monotonic()
    retried = 0
    for market, name in selected:
        if time.monotonic() - started >= min(60, max(0, recovery_seconds)):
            break
        retried += 1
        frame = FRAMES[name]
        end = frame.floor(as_of)
        lookback = frame.floor(history_start) if history_start is not None else end
        start = frame.shift(lookback, -frame.count)
        _, pages, error = fetch((market, name, end, start, store.ranges(market, name)))
        for bars, coverage in pages:
            store.save_page(market, name, bars, coverage)
        if isinstance(error, Blocked):
            raise error
        if error is None:
            # A successful request need not return a candle for every slot.
            errors[market].pop(name, None)
            if not errors[market]:
                errors.pop(market)
            recovered += 1
        else:
            errors[market][name] = str(error)
    if recovery:
        print(f'Frame recovery: {len(recovery)} temporary failures, {retried} retried, {recovered} request sequences completed')
    return errors


def value_matches(left, right):
    return math.isclose(left, right, rel_tol=2e-8, abs_tol=1e-7)


RESOLUTION_PAIRS = (('h1', 'm15', 6), ('h4', 'h1', 2), ('day', 'h4', 2))


def subframe_mismatches(parent, child, parent_bars, children, parent_ranges, child_ranges, start, end):
    frame = FRAMES[parent]
    groups = defaultdict(dict)
    for bar in children:
        groups[frame.floor(bar.t)][bar.t] = bar
    anchors = {bar.t: bar for bar in parent_bars}
    for t in sorted(anchors.keys() | groups.keys()):
        until = frame.shift(t, 1)
        if not start <= t < until <= end or not all(
            any(a <= t and until <= b for a, b in ranges) for ranges in (child_ranges, parent_ranges)
        ):
            continue
        group, aggregate = groups.get(t, {}), anchors.get(t)
        if aggregate is None or not (
            value_matches(sum(bar.volume for bar in group.values()), aggregate.volume)
            and value_matches(sum(bar.value for bar in group.values()), aggregate.value)
        ):
            absent = [i for i in range(t, until, FRAMES[child].seconds) if i not in group]
            yield t, absent


def check_subframes(store, market, as_of):
    """Cross-check fully observed intervals against exchange aggregations."""
    issues = []
    for parent, child, slots in RESOLUTION_PAIRS:
        frame = FRAMES[parent]
        end = frame.floor(as_of)
        start = frame.shift(end, -slots)
        pairs = subframe_mismatches(
            parent, child, store.bars(market, parent, start, end), store.bars(market, child, start, end),
            store.ranges(market, parent), store.ranges(market, child), start, end,
        )
        for t, absent in pairs:
            issues.append({'parent': parent, 'child': child, 'start_utc': iso(t),
                           'unverified_child_slots': [iso(i) for i in absent]})
    return issues


def trade_flow(client, market, end, m15_bars, max_pages=8, now=None):
    """Count a closed hour only after its API ticks reconcile with all four candles."""
    start = end - 3600
    candles = {bar.t: bar for bar in m15_bars if start <= bar.t < end}
    blank = {
        'status': 'missing', 'reason': None, 'start_utc': iso(start), 'end_utc': iso(end),
        'trade_count': None, 'buy_value_share': None, 'buy_sell_value_ratio': None,
        'cvd_base': None, 'cvd_krw': None,
    }
    if len(candles) != 4:
        return dict(blank, reason='closed_m15_candles_missing')
    start_dt = datetime.fromtimestamp(start, UTC)
    now = datetime.now(UTC) if now is None else now
    days_ago = (now.date() - start_dt.date()).days
    if not 0 <= days_ago <= 7:
        return dict(blank, reason='trade_history_outside_upbit_retention')
    # At 00:00 UTC the hour belongs entirely to the previous day.
    params = {'market': market, 'count': 500}
    close_dt = datetime.fromtimestamp(end, UTC)
    if close_dt.date() == start_dt.date():
        cutoff = close_dt.strftime('%H:%M:%S')
    else:
        # Omitting "to" on a previous UTC day includes trades in its last second.
        cutoff = None
    if cutoff is not None:
        params['to'] = cutoff
    if days_ago:
        params['days_ago'] = days_ago
    groups = {t: {'BID': [0.0, 0.0], 'ASK': [0.0, 0.0]} for t in candles}
    seen = set()
    previous_ms = None
    covered = False
    exhausted = False
    trade_count = 0
    try:
        for _ in range(max_pages):
            rows = client.get('trades/ticks', **params)
            for row in rows:
                seq = str(row['sequential_id'])
                timestamp = int(row['timestamp'])
                if (seq in seen or (previous_ms is not None and timestamp > previous_ms)
                        or row.get('market') != market):
                    return dict(blank, reason='invalid_trade_pagination')
                previous_ms = timestamp
                seen.add(seq)
                if timestamp < start * 1000:
                    covered = True
                    break
                if timestamp >= end * 1000:
                    continue
                bucket = groups[timestamp // 900000 * 900]
                side = bucket[row['ask_bid']]
                volume, price = float(row['trade_volume']), float(row['trade_price'])
                if not all(math.isfinite(n) and n > 0 for n in (volume, price)):
                    return dict(blank, reason='invalid_trade')
                trade_count += 1
                side[0] += volume
                side[1] += volume * price
            exhausted = len(rows) < params['count']
            if covered or exhausted:
                break
            params['cursor'] = str(rows[-1]['sequential_id'])
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        if isinstance(exc, Blocked):
            raise
        return dict(blank, reason=f'trade_api: {exc}')
    if not covered and not exhausted:
        return dict(blank, reason='trade_page_budget_exhausted')
    # The completed cursor chain must also match independent candle totals.
    for t, sides in groups.items():
        buy, sell = sides['BID'], sides['ASK']
        if not (math.isclose(buy[0] + sell[0], candles[t].volume, rel_tol=1e-12, abs_tol=1e-8)
                and math.isclose(buy[1] + sell[1], candles[t].value, rel_tol=1e-12, abs_tol=1e-7)):
            return dict(blank, reason='trades_do_not_reconcile_with_candles')
    buy_v = sum(sides['BID'][0] for sides in groups.values())
    sell_v = sum(sides['ASK'][0] for sides in groups.values())
    buy_q = sum(sides['BID'][1] for sides in groups.values())
    sell_q = sum(sides['ASK'][1] for sides in groups.values())
    # Count in-window ticks only, independent of pagination boundary records.
    return dict(blank, status='verified', reason=None, trade_count=trade_count,
                buy_value_share=buy_q / (buy_q + sell_q) if buy_q + sell_q else None, buy_sell_value_ratio=buy_q / sell_q if sell_q else None,
                cvd_base=buy_v - sell_v, cvd_krw=buy_q - sell_q)
