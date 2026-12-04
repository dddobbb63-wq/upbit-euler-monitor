"""Read-only paper execution screen for preselected Upbit KRW candidates."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import time

from surge.cross_venue import get
from surge.market import utc
from surge.readable_snapshot import STABLE

MAX_MARKETS = 4
MAX_QUOTE_AGE_MS = 5000
MAX_REPORT_AGE_MS = 15 * 60 * 1000
MAX_CANDLE_AGE_MS = 75 * 60 * 1000
ORDER_KRW = 500_000                 # Fixed diagnostic notional, not allocation advice
FEE = .0005                         # Research assumption, not an account fee quote
MAX_SPREAD_BPS = 50
MAX_IMMEDIATE_LOSS_BPS = 100
MAX_CHASE_BPS = 200
MARKET = re.compile(r'KRW-[A-Z0-9]+\Z')


def finite(x):
    return type(x) in (int, float) and isfinite(x)


def levels(book, market, now_ms):
    if not isinstance(book, dict) or book.get('market') != market or not finite(book.get('level')) or book['level'] != 0:
        raise ValueError('missing_or_wrong_book')
    t = book.get('timestamp')
    if type(t) is not int or t <= 0 or not 0 <= now_ms - t <= MAX_QUOTE_AGE_MS:
        raise ValueError('stale_or_future_book')
    units = book.get('orderbook_units')
    if not isinstance(units, list) or not 1 <= len(units) <= 30:
        raise ValueError('invalid_depth')
    asks, bids = [], []
    for u in units:
        if not isinstance(u, dict):
            raise ValueError('invalid_depth')
        for side, rows in (('ask', asks), ('bid', bids)):
            p, q = u.get(side+'_price'), u.get(side+'_size')
            if not (finite(p) and 1e-12 <= p <= 1e12 and finite(q) and 0 <= q <= 1e18 and isfinite(p*q)):
                raise ValueError('invalid_depth')
            if rows and ((p <= rows[-1][0]) if side == 'ask' else (p >= rows[-1][0])):
                raise ValueError('unordered_depth')
            rows.append((p,q))
    if asks[0][0] <= bids[0][0] or asks[0][1] <= 0 or bids[0][1] <= 0:
        raise ValueError('invalid_top_of_book')
    return asks, bids


def sweep_asks(asks, budget):
    units, remaining = 0., budget
    for price, size in asks:
        take = min(remaining, price * size)
        units += take / price
        remaining -= take
        if remaining <= 1e-8:
            return units
    return None


def sweep_bids(bids, units):
    cash, remaining = 0., units
    for price, size in bids:
        take = min(remaining, size)
        cash += take * price
        remaining -= take
        if remaining <= max(1e-15, units * 1e-12):
            return cash
    return None


def screen(market, book, now_ms, reference=None, order_krw=ORDER_KRW):
    if type(now_ms) is not int or now_ms <= 0 or type(order_krw) is not int or not 5000 <= order_krw <= 10_000_000:
        raise ValueError('Invalid clock or diagnostic notional')
    if not isinstance(market, str) or not MARKET.fullmatch(market) or market in STABLE:
        return {'market': market, 'status': 'blocked', 'reasons': ['ineligible_market']}
    if reference is not None and not (finite(reference) and 1e-12 <= reference <= 1e12):
        return {'market': market, 'status': 'unknown', 'reasons': ['invalid_reference_price']}
    try:
        asks, bids = levels(book, market, now_ms)
    except ValueError as exc:
        return {'market': market, 'status': 'unknown', 'reasons': [str(exc)]}
    a, b = asks[0][0], bids[0][0]
    mid = b + (a-b)/2
    spread = (a-b) / mid * 10_000
    reasons = ['wide_spread'] if spread > MAX_SPREAD_BPS else []
    before_fee = order_krw / (1 + FEE)
    units = sweep_asks(asks, before_fee)
    if units is None:
        return {'market': market, 'status': 'blocked', 'reasons': reasons + ['insufficient_ask_depth'],
                'spread_bps': spread, 'quote_at_ms': book['timestamp']}
    entry = before_fee / units
    exit_quote = sweep_bids(bids, units)
    cost = (1 - exit_quote * (1 - FEE) / order_krw) * 10_000 if exit_quote is not None else None
    if cost is None:
        reasons.append('insufficient_bid_depth')
    elif cost > MAX_IMMEDIATE_LOSS_BPS:
        reasons.append('estimated_round_trip_cost_too_high')
    chase = (entry / reference - 1) * 10_000 if reference is not None else None
    if chase is not None and chase > MAX_CHASE_BPS:
        reasons.append('price_already_moved')
    return {'market': market, 'status': 'blocked' if reasons else 'paper_pass', 'reasons': reasons,
            'quote_at_ms': book['timestamp'], 'spread_bps': spread,
            'entry_vwap_krw': entry, 'immediate_exit_vwap_krw': exit_quote / units if exit_quote is not None else None,
            'round_trip_cost_bps': cost, 'entry_vs_reference_bps': chase}


def candidate_references(report, now_ms):
    cutoff = int(utc(report['as_of_utc']).timestamp() * 1000)
    generated = int(utc(report['available_at_utc']).timestamp() * 1000)
    if (not 0 <= now_ms - generated <= MAX_REPORT_AGE_MS
            or not cutoff <= generated or now_ms - cutoff > MAX_CANDLE_AGE_MS):
        raise ValueError('stale_or_future_candidate_report')
    rows = report['forecast_watch']['rankings']['surge_4h']
    ordered = {}
    for row in rows[:MAX_MARKETS]:
        m, p = row['market'], row['price']
        if m in ordered:
            raise ValueError('duplicate_candidate')
        ordered[m] = p
    return ordered


def capture(candidates, notional=ORDER_KRW, *, now=lambda: time.time_ns()//1_000_000, get_book=get,
            require_reference=True):
    if len(candidates) > MAX_MARKETS:
        raise ValueError('Too many candidates')
    requested = [m for m, reference in candidates.items() if isinstance(m, str) and MARKET.fullmatch(m) and m not in STABLE
                 and (not require_reference or finite(reference) and 1e-12 <= reference <= 1e12)]
    raw, failure = [], None
    if requested:
        try:
            raw = get_book('upbit', '/orderbook', markets=','.join(requested), level='0', count=30)
            if not isinstance(raw, list) or any(not isinstance(b, dict) or b.get('market') not in requested for b in raw):
                raw, failure = [], 'invalid_book_response'
            elif len({b['market'] for b in raw}) != len(raw):
                raw, failure = [], 'duplicate_book_response'
        except (OSError, ValueError):
            failure = 'book_fetch_failed'
    captured_at = now()
    by_market = {b['market']: b for b in raw}
    rows = []
    for m, p in candidates.items():
        if require_reference and (not finite(p) or not 1e-12 <= p <= 1e12):
            rows.append({'market': m, 'status': 'unknown', 'reasons': ['missing_reference_price']})
        elif failure and m in requested:
            rows.append({'market': m, 'status': 'unknown', 'reasons': [failure]})
        else:
            row = screen(m, by_market.get(m), captured_at, p, notional)
            if not require_reference and row['status'] == 'paper_pass':
                row['status'] = 'quote_ok'
            rows.append(row)
    return {'mode': 'paper_execution_screen' if require_reference else 'orderbook_diagnostics_only',
            'captured_at_ms': captured_at, 'order_krw': notional, 'fee_each_side': FEE,
            'baseline_markets': list(candidates),
            'paper_pass_markets': [row['market'] for row in rows if row['status']=='paper_pass'] if require_reference else [],
            'rows': rows, 'raw_books': raw, 'live_alert_allowed': False,
            'limitations': ['Displayed depth can change before a human order arrives.',
                            'Immediate reverse sweep is a liquidity/cost stress check, not a future exit.',
                            'Paper eligibility does not measure 4h surge precision or profitability.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument('--report', type=Path, help='Fresh surge_latest.json; paper candidates only')
    src.add_argument('--markets', nargs='+', help='Explicit markets for a public API smoke test; no signals')
    p.add_argument('--notional', type=int, default=ORDER_KRW)
    args = p.parse_args()
    if not 5000 <= args.notional <= 10_000_000:
        p.error('Diagnostic notional must be 5,000–10,000,000 KRW')
    if args.report:
        raw = args.report.read_bytes()
        source = json.loads(raw)
        candidates = candidate_references(source, time.time_ns()//1_000_000)
        result = capture(candidates, args.notional)
        candidate_references(source, result['captured_at_ms'])  # recheck after network latency
        result['source_sha256'] = sha256(raw).hexdigest()
        result['source_as_of_utc'] = source['as_of_utc']
        result['source_available_at_utc'] = source['available_at_utc']
    else:
        if len(args.markets) != len(set(args.markets)) or len(args.markets) > MAX_MARKETS:
            p.error('At most four unique markets')
        result = capture(dict.fromkeys(args.markets), args.notional, require_reference=False)
    print(json.dumps(result, allow_nan=False, ensure_ascii=False))


if __name__ == '__main__':
    main()
