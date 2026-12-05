"""Run with `python -m surge scan`, `backtest`, or `smoke`."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
from pathlib import Path
from time import monotonic

from collect import WATCH
from surge import backtest
from surge.forecast import DAY_TARGETS, FORECAST_VERSION, reversal_watch, watch_lists
from surge.ingest import BASE_FRAMES, check_subframes, collect_frames, trade_flow, sparse_hour_flow
from surge.market import Blocked, FRAMES, Store, UTC, Upbit, iso, utc
from surge.scoring import WEIGHTS, evaluate
from surge.shadow_quality import trade_event_context


def atomic_write(path, content):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(content, encoding='utf-8')
    temporary.replace(path)


def save_json(path, payload):
    atomic_write(path, json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2) + '\n')


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}


def refresh_summary(out, store, as_of):
    path = out / 'backtest_summary.json'
    previous = load_json(path)
    archived = previous.get('archived', {})
    archived_end = archived.get('end_utc', '')[:10]
    if archived_end != iso(as_of)[:10] or archived.get('schema_version') != backtest.REPORT_VERSION:
        archived = backtest.run(store, as_of, 180)
    benchmark = previous.get('retrospective_benchmark')
    save_json(path, {
        'schema_version': backtest.REPORT_VERSION, 'as_of_utc': iso(as_of), 'status': archived['status'],
        'archived': archived, 'retrospective_benchmark': benchmark,
        'independent_forecast_benchmark': previous.get('independent_forecast_benchmark'),
        'staged_benchmark': previous.get('staged_benchmark'),
        'extended_history_benchmark': previous.get('extended_history_benchmark'),
    })


def scan(client, store, out, as_of, trade_pages=8):
    started = previous = monotonic()
    stages = {}
    def mark(name):
        nonlocal previous
        now = monotonic()
        stages[name] = round(now - previous, 3)
        previous = now
    markets = client.markets()
    if 'KRW-BTC' not in markets:
        raise RuntimeError('Upbit returned no KRW-BTC in the KRW universe')
    # Warning status first becomes known at observation, not the earlier candle cutoff.
    observed = int(datetime.now(UTC).timestamp())
    store.save_universe(observed, markets)
    try:
        tickers = client.tickers()
        ticker_error = None
    except Blocked:
        raise
    except (OSError, RuntimeError) as error:
        tickers, ticker_error = {}, str(error)
    mark('market_and_ticker')
    btc = 'KRW-BTC'
    errors = collect_frames(client, store, as_of, [(m, f) for m in sorted(markets) for f in BASE_FRAMES])
    mark('base_frame_collection')
    issues = {m: check_subframes(store, m, as_of) for m in markets}
    views = {m: {f: store.window(m, f, as_of, {
        int(utc(t).timestamp()) for issue in issues[m] if issue['child'] == f
        for t in issue['unverified_child_slots']
    }) for f in BASE_FRAMES} for m in markets}

    def score(market, flow=None):
        return evaluate(market, views[market], views[btc], as_of, markets[market],
                        tickers.get(market), errors.get(market), issues[market], flow)

    rows = sorted((score(m) for m in markets), key=lambda row: (-row['score'], row['market']))
    mark('initial_scoring_and_reconciliation')
    forecast_markets = {row['market'] for picks in watch_lists(rows, backtest.K).values() for row in picks}
    reversal_markets = {row['market'] for row in reversal_watch(rows, backtest.K)}
    watch = sorted((WATCH & markets.keys()) | forecast_markets | reversal_markets | {
        row['market'] for row in [r for r in rows if r['signal_eligible']][:12]
    })
    m5_errors = collect_frames(client, store, as_of, [(m, 'm5') for m in watch])
    for market in watch:
        errors.setdefault(market, {}).update(m5_errors.get(market, {}))
        views[market]['m5'] = store.window(market, 'm5', as_of)

    mark('watch_m5_collection')

    def collect_trade(market):
        if issues[market]:
            return {'status': 'missing', 'reason': 'candle_aggregate_mismatch',
                    'cvd_base': None, 'cvd_krw': None, 'buy_value_share': None,
                    'buy_sell_value_ratio': None}
        return trade_flow(client, market, as_of, views[market]['m15'].bars, max_pages=trade_pages)

    with ThreadPoolExecutor(max_workers=12) as pool:
        flows = dict(zip(watch, pool.map(collect_trade, watch)))
    # Bounded research sidecar only; never feeds production score or eligibility.
    sparse_flows={}
    for market in sorted(m for m,f in flows.items() if f.get('reason')=='closed_m15_candles_missing' and not issues[m] and not errors.get(m,{}).get('m15') and not errors.get(m,{}).get('h1'))[:4]:
        sparse_flows[market]=sparse_hour_flow(client,store,market,as_of,max_pages=min(trade_pages,4))
    mark('trade_collection')
    rows = [score(row['market'], flows[row['market']]) if row['market'] in flows else row for row in rows]
    rows.sort(key=lambda row: (-row['score'], row['market']))
    # Research channel only; existing scores and eligibility are untouched.
    for row in rows:
        if row['market'] in sparse_flows:row['sparse_hour_flow_research']=sparse_flows[row['market']]
        gap_context={}
        for f in ('h1','m15'):
            q=row['data_quality'][f]
            if q.get('no_trade_intervals',0)>0 and q.get('unverified_intervals')==0 and not q.get('api_error') and not issues[row['market']]:
                frame=FRAMES[f];end=frame.floor(as_of)
                gap_context[f]=trade_event_context(store.bars(row['market'],f,frame.shift(end,-frame.count),end),q,frame,end)
        if gap_context:row['trade_event_research']=gap_context
    fresh = sum(r['data_quality']['h1']['contiguous'] > 0 and not r['data_quality']['h1']['api_error']
                for r in rows)
    failed = sum(bool(r.get('h1') or r.get('m15') or r.get('h4')) for r in errors.values())
    if not fresh or failed / len(rows) > .25 or not views[btc]['h1'].bars:
        raise RuntimeError(f'Surge coverage too low to publish: {fresh}/{len(rows)} fresh h1; {failed} API failures')

    mark('final_scoring')
    refresh_summary(out, store, as_of)
    mark('archived_backtest_refresh')
    available = datetime.now(UTC).isoformat()
    for row in rows:
        row.update(as_of_utc=iso(as_of), available_at_utc=available)
    eligible = [r for r in rows if r['signal_eligible']]
    signals = [r for r in eligible if r['signal']]
    rankings = watch_lists(rows, backtest.K)
    rebounds = reversal_watch(rows, backtest.K)
    from surge.quiet_base import watch as quiet_base_watch
    quiet = quiet_base_watch(rows)
    report = {
        'quiet_base_watch': quiet,
        'schema_version': '2.1', 'as_of_utc': iso(as_of), 'available_at_utc': available,
        'market_observed_utc': iso(observed), 'market_count': len(markets), 'fresh_h1_count': fresh,
        'eligible_count': len(eligible), 'signal_count': len(signals),
        'verified_trade_count': sum(f['status'] == 'verified' for f in flows.values()),
        'timing': {'stage_seconds': stages, 'pre_report_seconds': round(monotonic()-started,3),
                   'candle_to_available_seconds': round(utc(available).timestamp()-as_of,3)},
        'weights': WEIGHTS, 'ticker_error': ticker_error, 'api_errors': {m: e for m, e in errors.items() if e},
        'signals': signals, 'top_eligible': eligible[:15],
        'forecast_watch': {'status': 'experimental_ranking', 'version': FORECAST_VERSION,
                           'horizon_origin': 'confirmed_publication',
                           'horizon_hours': {key: 24 if key in DAY_TARGETS else 4 for key in rankings},
                           'rankings': rankings},
        'reversal_watch': {'status': 'experimental_reversal', 'horizon_hours': 24, 'rankings': rebounds},
    }
    md = ['# Surge V2.0', '', f"- 완료 캔들 기준 {iso(as_of)}",
          f"- 신규 신호 {len(signals)}개 / 분석 대상 {len(markets)}개 / 적격 {len(eligible)}개",
          '', '| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |',
          '|---|---:|---:|---|---|---|']
    for row in eligible[:15]:
        risk = row['risks'] or (['체결 수급 미확인'] if row['missing']['trade_flow'] else [])
        state = '탐지' if row['signal'] else '관찰'
        md.append(f"| {row['market']} | {row['score']:.2f} | {row['price'] or '—'} | {state} | "
                  f"{', '.join(row['reasons']) or '—'} | {', '.join(risk) or '—'} |")
    md.extend(['', '## 실험 관찰 순위', '',
               f"- 4시간 +5% 후보 {', '.join(row['market'] for row in rankings['surge_4h']) or '없음'}",
               f"- 4시간 비용 차감 후 상승 후보 {', '.join(row['market'] for row in rankings['net_up_4h']) or '없음'}"])
    for key, goal in DAY_TARGETS.items():
        md.append(f"- 24시간 +{goal:.0%} 후보 {', '.join(row['market'] for row in rankings[key]) or '없음'}")
    md.extend([f"- 장기 하락 후 급반등 후보 {', '.join(row['market'] for row in rebounds) or '없음'}",
               '- 순위 점수는 검증 중인 우선순위입니다.', '',
               '전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.'])
    md.extend(['', '## Quiet-base research watch (not a trading signal)',
               '- Quiet base: ' + (', '.join(r['market'] for r in quiet['rankings']) or 'none'),
               '- Timing unconfirmed: ' + (', '.join(r['market'] for r in quiet['timing_unconfirmed']) or 'none'),
               '- Already moved: ' + (', '.join(r['market'] for r in quiet['late_confirmations']) or 'none'),
               '- Low liquidity, negative CMF and missing flow remain explicit risks.'])
    save_json(out / 'surge_latest.json', report)
    save_json(out / 'surge_all_scores.json', rows)
    atomic_write(out / 'surge_latest.md', '\n'.join(md) + '\n')
    store.save_scores(as_of, rows)
    mark('report_and_archive_write')
    print('Surge stage timings: '+json.dumps({'stage_seconds':stages,'total_seconds':round(monotonic()-started,3)}))
    print(f'Surge: {len(markets)} markets, {fresh} fresh h1, {len(signals)} signals, '
          f'{report["verified_trade_count"]} reconciled trade windows')


def smoke(client, store, as_of):
    markets = client.markets()
    tickers = client.tickers()
    market = 'KRW-BTC'
    if market not in markets or market not in tickers or len(markets) < 2:
        raise RuntimeError('Upbit market or ticker feed unavailable')
    errors = collect_frames(client, store, as_of, [(market, f) for f in FRAMES])
    windows = {f: store.window(market, f, as_of) for f in FRAMES}
    issues = check_subframes(store, market, as_of)
    if errors or issues or any(w.quality['contiguous'] < min(20, FRAMES[f].count) for f, w in windows.items()):
        raise RuntimeError(f'Upbit candle smoke failed: {errors}; aggregates={issues}; '
                           f'continuity={[(f, w.quality["contiguous"]) for f, w in windows.items()]}')
    # High-turnover markets might exceed the trade pagination budget. Verify the endpoint
    # independently, then confirm that the engine respects the null contract on truncation.
    ticks = client.get('trades/ticks', market=market, count=2)
    if not ticks or not all({'sequential_id', 'timestamp', 'ask_bid'} <= row.keys() for row in ticks):
        raise RuntimeError('Trade endpoint returned no usable sample')
    flow = trade_flow(client, market, as_of, windows['m15'].bars, max_pages=1)
    if flow['reason'] and flow['reason'].startswith('trade_api:'):
        raise RuntimeError(flow['reason'])
    if flow['status'] == 'missing' and (flow['cvd_base'] is not None or flow['cvd_krw'] is not None):
        raise RuntimeError('Unverified CVD escaped the missing-data guard')
    print(f'Upbit API smoke: {len(markets)} KRW markets, 7 candle frames, '
          f'aggregate reconciliation and trade endpoint; BTC CVD {flow["status"]} ({flow["reason"]})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', default='.surge-state/history.sqlite3', type=Path)
    parser.add_argument('--output', default='output', type=Path)
    parser.add_argument('--as-of', type=utc, help='UTC candle cutoff, rounded down to the hour')
    commands = parser.add_subparsers(dest='command', required=True)
    live = commands.add_parser('scan')
    live.add_argument('--trade-pages', default=8, type=int, choices=range(1, 41), metavar='1–40')
    commands.add_parser('smoke')
    replay = commands.add_parser('backtest')
    replay.add_argument('--days', type=int, choices=range(180, 366), default=180, metavar='180–365')
    replay.add_argument('--markets', nargs='+', default=(), help='Explicit KRW cohort for exploratory replay')
    replay.add_argument('--fetch', action='store_true', help='Fetch candle history for the named cohort')
    replay.add_argument('--stage-sizes', nargs='+', type=int, help='Ascending prefix sizes for the ordered market cohort')
    args = parser.parse_args()
    if args.as_of is not None and args.as_of > datetime.now(UTC):
        parser.error('--as-of cannot be in the future')
    if args.command == 'scan' and args.as_of is not None:
        parser.error('scan uses the current hour; use backtest for historical cutoffs')
    if args.command == 'backtest' and (args.fetch or args.stage_sizes) and not args.markets:
        parser.error('--fetch and --stage-sizes need --markets')
    if args.command == 'backtest' and any(not m.startswith('KRW-') for m in args.markets):
        parser.error('--markets requires KRW market identifiers')
    as_of = FRAMES['h1'].floor(int((args.as_of or datetime.now(UTC)).timestamp()))
    args.output.mkdir(parents=True, exist_ok=True)
    store = Store(args.db)
    try:
        if args.command == 'smoke':
            smoke(Upbit(), store, as_of)
        elif args.command == 'scan':
            scan(Upbit(), store, args.output, as_of, args.trade_pages)
        else:
            client = Upbit() if args.fetch else None
            path = args.output / 'backtest_summary.json'
            previous = load_json(path)
            if args.stage_sizes:
                stages = backtest.run_stages(store, as_of, args.days, args.markets, args.stage_sizes, client)
                previous['staged_benchmark'] = stages
                report = stages[-1]['report']
            else:
                report = backtest.run(store, as_of, args.days, markets=args.markets, client=client)
                previous['retrospective_benchmark' if args.markets else 'archived'] = report
            previous.update(schema_version=backtest.REPORT_VERSION, as_of_utc=iso(as_of), status=report['status'])
            save_json(path, previous)
            print(f'Backtest: {report["status"]}; {report["observed_signal_hours"]} observed decision hours')
    finally:
        store.close()


if __name__ == '__main__':
    main()
