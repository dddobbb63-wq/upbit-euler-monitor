import contextlib
import csv
from datetime import datetime, timedelta
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import collect
from surge.__main__ import scan
from surge.backtest import Signal, archived_label_bars, forecast_comparison, metrics, net_return, outcome, summarize
from surge.forecast import FORECAST_VERSION, watch_lists
from surge.indicators import indicators, relative
from surge.ingest import check_subframes, trade_flow
from surge.market import Blocked, Candle, FRAMES, Store, UTC, Upbit, fetch_frame, iso, utc, window
from surge.scoring import EULER_AVAILABLE, WEIGHTS, evaluate, euler_similarity

AS_OF = int(datetime(2026, 11, 30, 13, tzinfo=UTC).timestamp())


def bar(t, price=100, volume=10):
    return Candle(t, price, price + 1, price - 1, price, volume, price * volume)


def wire(candle, market='KRW-TEST'):
    return dict(market=market, candle_date_time_utc=iso(candle.t), opening_price=candle.open,
                high_price=candle.high, low_price=candle.low, trade_price=candle.close,
                candle_acc_trade_volume=candle.volume, candle_acc_trade_price=candle.value)


class CandlesTest(unittest.TestCase):
    def test_calendar_and_partial_candle(self):
        month = FRAMES['month']
        march = int(utc('2024-03-01').timestamp())
        february = month.shift(march, -1)
        self.assertEqual(march - february, 29 * 86400)
        week = FRAMES['week']
        self.assertEqual(iso(week.floor(AS_OF)), '2026-11-30T00:00:00+00:00')
        view = window(month, march + 10, [bar(february), bar(march)], [(february, march)])
        self.assertEqual(view.bars, [bar(february)])
        self.assertEqual(view.quality['observed'], 1)

    def test_gap_classification_and_no_fill(self):
        frame = FRAMES['h1']
        bars = [bar(AS_OF - n * 3600) for n in (4, 2, 1)]
        missing = AS_OF - 3 * 3600
        proven = window(frame, AS_OF, bars, [(AS_OF - 4 * 3600, AS_OF)])
        unknown = window(frame, AS_OF, bars, [(AS_OF - 4 * 3600, AS_OF)], {missing})
        self.assertEqual((proven.quality['no_trade_intervals'], len(proven.bars)), (1, 2))
        self.assertEqual(unknown.quality['no_trade_intervals'], 0)
        self.assertEqual(unknown.quality['unverified_intervals'], 197)

    def test_cache_bounds_and_pagination(self):
        calls = []
        resolution = FRAMES['h1']

        class Client:
            def get(self, path, market, to, count):
                calls.append((to, count))
                end = int(utc(to).timestamp())
                return [wire(bar(end - 3600 * i)) for i in range(1, count + 1)]

        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'archive.sqlite3'
            store = Store(db)
            start = resolution.shift(AS_OF, -201)
            for rows, span in fetch_frame(Client(), 'KRW-TEST', 'h1', AS_OF, start, []):
                store.save_page('KRW-TEST', 'h1', rows, span)
            self.assertEqual([count for _, count in calls], [200, 1])
            self.assertEqual(store.ranges('KRW-TEST', 'h1'), [(start, AS_OF)])
            store.close()
            store = Store(db)
            window_end = AS_OF + 3600
            for rows, span in fetch_frame(Client(), 'KRW-TEST', 'h1', window_end, start,
                                          store.ranges('KRW-TEST', 'h1')):
                store.save_page('KRW-TEST', 'h1', rows, span)
            self.assertEqual(calls[-1][1], 2)
            self.assertEqual(len(calls), 3)
            self.assertEqual(store.ranges('KRW-TEST', 'h1'), [(start, window_end)])
            self.assertEqual(store.window('KRW-TEST', 'h1', window_end).quality['contiguous'], 200)
            store.close()

    def test_positive_volume_with_rounded_zero_notional(self):
        row = wire(Candle(AS_OF - 900, .000412, .000412, .000412, .000412, 9e-8, 0))
        parsed = Candle.read(row, FRAMES['m15'], 'KRW-TEST')
        self.assertEqual(parsed.value, 0)
        sample = [Candle(parsed.t + i * 900, parsed.open, parsed.high, parsed.low, parsed.close,
                         parsed.volume, parsed.value) for i in range(61)]
        self.assertIsNone(indicators(sample)['rvol20'])
        self.assertIsNone(euler_similarity(sample, AS_OF))

    def test_api_partial_rows_do_not_certify_gaps(self):
        class Client:
            def get(self, *args, **kwargs):
                return [wire(bar(AS_OF))]

        with self.assertRaisesRegex(ValueError, 'pagination'):
            list(fetch_frame(Client(), 'KRW-TEST', 'h1', AS_OF, AS_OF - 3600, []))

    def test_multiframe_mismatch_identifies_unverified_child(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Store(Path(directory) / 'test.sqlite3')
            start = AS_OF - 3600
            store.save_page('KRW-TEST', 'h1', [bar(start, volume=40)], (start, AS_OF))
            store.save_page('KRW-TEST', 'm15', [bar(start + 900 * n) for n in (0, 1, 3)], (start, AS_OF))
            issue = check_subframes(store, 'KRW-TEST', AS_OF)[0]
            self.assertEqual(issue['unverified_child_slots'], [iso(start + 1800)])
            self.assertEqual(archived_label_bars(store, 'KRW-TEST', start, AS_OF), {})
            store.close()


class ClientTest(unittest.TestCase):
    @patch('surge.market.time.sleep')
    @patch('surge.market.urlopen')
    def test_418_stops_future_requests(self, request, sleep):
        request.side_effect = HTTPError('', 418, 'Blocked', {}, None)
        client = Upbit(spacing=0)
        with self.assertRaises(Blocked):
            client.markets()
        with self.assertRaises(Blocked):
            client.tickers()
        self.assertEqual(request.call_count, 1)

    @patch('surge.market.urlopen')
    def test_429_honors_retry_after(self, request):
        class Response(io.StringIO):
            headers = {'Remaining-Req': 'group=candle; min=600; sec=0'}

        request.side_effect = [HTTPError('', 429, 'Limited', {'Retry-After': '7'}, None), Response('[]')]
        client = Upbit(spacing=0)
        with patch.object(client, 'defer') as defer, patch('surge.market.time.sleep'):
            self.assertEqual(client.get('candles/days'), [])
        self.assertEqual([call.args[0] for call in defer.call_args_list], [7, 1])


class IndicatorTest(unittest.TestCase):
    def test_known_uptrend_and_warmup(self):
        series = [bar(i * 900, 100 + i) for i in range(130)]
        info = indicators(series, series)
        self.assertAlmostEqual(info['rsi'], 100)
        self.assertAlmostEqual(info['macd'], 7)
        self.assertAlmostEqual(info['ema']['120'], 169.5)
        self.assertAlmostEqual(info['atr'], 2)
        self.assertAlmostEqual(info['adx'], 100)
        self.assertAlmostEqual(info['vwap20'], 219.5)
        self.assertEqual(info['obv'], 1290)
        self.assertEqual(info['btc_relative_strength'], 0)
        self.assertTrue(info['ichimoku_span_b_projected'] > info['ichimoku_cloud_b_now'])
        self.assertIsNone(indicators(series[:4])['ema']['5'])
        self.assertIsNone(relative(series, series[:-1], 12))

    def test_new_market_and_warning_filter(self):
        views = {
            name: window(f, AS_OF, [bar(f.shift(f.floor(AS_OF), -1))], [])
            for name, f in FRAMES.items()
        }
        result = evaluate('KRW-NEW', views, {}, AS_OF, {'market_event': {'warning': True}})
        self.assertFalse(result['signal'])
        self.assertEqual(result['filters']['market_warning'], 'caution')
        self.assertEqual(result['filters']['reliability'], 'insufficient')
        self.assertEqual(result['filters']['long_trend'], 'insufficient')
        self.assertEqual(result['data_quality']['month']['unverified_intervals'], 35)
        self.assertIsNone(result['euler_similarity'])

    def test_legacy_template_and_offline_csv(self):
        latest = FRAMES['day'].floor(AS_OF)
        days = [bar(latest - i * 86400) for i in range(61, 0, -1)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            fixture = path / 'candles.csv'
            rows = [wire(c) for c in days]
            with fixture.open('w') as outf:
                writer = csv.DictWriter(outf, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            with patch.object(sys, 'argv', ['collect.py', '--offline-csv', str(fixture), '--output', str(path)]):
                with contextlib.redirect_stdout(io.StringIO()):
                    collect.main()
            row = json.loads((path / 'all_scores.json').read_text())[0]
            self.assertEqual(row['phase'], 'offline_unverified')
            self.assertEqual(row['daily_score'], euler_similarity(days, AS_OF))
            self.assertIsNone(euler_similarity(days, EULER_AVAILABLE - 1))
            self.assertTrue(all((path / name).is_file() for name in ('latest.json', 'latest.md', 'raw.json')))


class TradeTest(unittest.TestCase):
    def test_trade_flow_reconciles_and_rejects_partial_history(self):
        start = AS_OF - 3600
        bars = [bar(start + i * 900, volume=2) for i in range(4)]

        class Client:
            def __init__(self, complete):
                self.complete = complete

            def get(self, *args, **kwargs):
                return [
                    {'market': 'KRW-TEST', 'timestamp': candle.t * 1000, 'trade_price': 100,
                     'trade_volume': 2, 'ask_bid': 'BID' if i % 2 else 'ASK', 'sequential_id': i}
                    for i, candle in reversed(list(enumerate(bars))) if self.complete or i
                ]

        now = datetime.fromtimestamp(AS_OF, UTC)
        checked = trade_flow(Client(True), 'KRW-TEST', AS_OF, bars, now=now)
        self.assertEqual((checked['status'], checked['trade_count']), ('verified', 4))
        self.assertEqual((checked['buy_value_share'], checked['cvd_base']), (.5, 0))
        partial = trade_flow(Client(False), 'KRW-TEST', AS_OF, bars, now=now)
        self.assertEqual(partial['reason'], 'trades_do_not_reconcile_with_candles')
        self.assertIsNone(partial['cvd_base'])


    def test_sparse_flow_requires_evidence_and_reconciles_empty_slots(self):
        from surge.ingest import sparse_hour_flow
        start=AS_OF-3600
        bars=[bar(start,volume=2),bar(start+2700,volume=2)]
        class Archive:
            def bars(self,m,f,a,b):return bars if f=='m15' else [bar(start,volume=4)]
            def ranges(self,m,f):return [(start,AS_OF)]
        class Client:
            def get(self,*a,**kw):
                return [{'market':'KRW-TEST','timestamp':b.t*1000,'trade_price':100,'trade_volume':2,
                         'ask_bid':'BID','sequential_id':i} for i,b in reversed(list(enumerate(bars)))]
        now=datetime.fromtimestamp(AS_OF,UTC)
        result=sparse_hour_flow(Client(),Archive(),'KRW-TEST',AS_OF,now=now)
        self.assertEqual(result['status'],'verified')
        self.assertEqual(result['trade_count'],2)
        self.assertFalse(result['promotion_allowed'])
        self.assertEqual(trade_flow(Client(),'KRW-TEST',AS_OF,bars,now=now)['status'],'missing')
        class BadArchive(Archive):
            def ranges(self,m,f):return [(start,start+900)]
        self.assertEqual(sparse_hour_flow(Client(),BadArchive(),'KRW-TEST',AS_OF,now=now)['reason'],'unverified_sparse_hour')
        class BadClient(Client):
            def get(self,*a,**kw):
                rows=super().get(*a,**kw)
                rows.insert(1,{'market':'KRW-TEST','timestamp':(start+900)*1000,'trade_price':100,'trade_volume':2,
                               'ask_bid':'BID','sequential_id':99})
                return rows
        self.assertEqual(sparse_hour_flow(BadClient(),Archive(),'KRW-TEST',AS_OF,now=now)['reason'],'trade_in_verified_empty_slot')


class ReplayTest(unittest.TestCase):
    def test_entry_timing_and_gap_censoring(self):
        signal = Signal(AS_OF, 'KRW-TEST', dict.fromkeys(WEIGHTS, .6), True, AS_OF + 1800)
        bars = {AS_OF: bar(AS_OF, 999), AS_OF + 1800: bar(AS_OF + 1800),
                AS_OF + 2700: Candle(AS_OF + 2700, 100, 105, 100, 104, 10, 1000)}
        result = outcome(bars, signal, 1, .03)
        self.assertEqual(result.exit, AS_OF + 3600)
        self.assertAlmostEqual(result.net_return, net_return(100, 103))
        self.assertIsNone(outcome({k: v for k, v in bars.items() if k != AS_OF + 1800}, signal, 1, .03))
        self.assertFalse(outcome(bars, signal, 1, .20).hit)

    def test_ranking_and_production_threshold_differ(self):
        signal = Signal(AS_OF, 'KRW-TEST', dict.fromkeys(WEIGHTS, .5), True, AS_OF + 1800)
        candle = Candle(signal.entry, 100, 106, 100, 105, 1, 105)
        bars = {signal.entry: candle}
        labelled = {(signal.t, signal.market): outcome(bars, signal, 1, .03)}
        self.assertEqual(metrics([signal], labelled, {signal.market: bars}, WEIGHTS)['precision_at_k'], 1)
        self.assertEqual(metrics([signal], labelled, {signal.market: bars}, WEIGHTS, threshold=55)['signals_issued'], 0)

    def test_fixed_horizon_direction_uses_net_close_instead_of_high(self):
        signal = Signal(AS_OF, 'KRW-TEST', dict.fromkeys(WEIGHTS, .6), True, AS_OF + 1800)
        bars = {t: Candle(t, 100, 120, 98, 100.1, 10, 1000)
                for t in range(signal.entry, AS_OF + 4 * 3600, 900)}
        direction = outcome(bars, signal, 4, None)
        self.assertFalse(direction.hit)
        self.assertLess(direction.net_return, 0)
        self.assertTrue(outcome(bars, signal, 4, .05).hit)
        end = AS_OF + 4 * 3600 - 900
        bars[end] = Candle(end, 100, 120, 98, 100.4, 10, 1000)
        self.assertTrue(outcome(bars, signal, 4, None).hit)
        del bars[signal.entry + 900]
        self.assertIsNone(outcome(bars, signal, 4, None))

    def test_alert_metrics_count_all_alerts_and_respect_archived_decision(self):
        signals = [
            Signal(AS_OF, f'KRW-{i}', {}, True, AS_OF + 1800, score=60, issued=i > 0)
            for i in range(5)
        ]
        self.assertEqual(metrics(signals, {}, {}, WEIGHTS, with_portfolio=False)['signals_issued'], 3)
        threshold = metrics(signals, {}, {}, WEIGHTS, threshold=55, with_portfolio=False)
        self.assertEqual(threshold['signals_issued'], 5)
        self.assertIsNone(threshold['precision_at_k'])
        archived = metrics(signals, {}, {}, WEIGHTS, recorded=True, with_portfolio=False)
        self.assertEqual(archived['signals_issued'], 4)

    def test_forecast_comparison_uses_identical_candidate_set(self):
        signals, outcomes, labels = [], {}, {}
        for i in range(5):
            market = f'KRW-{i}'
            forecast = (None if i == 4 else
                        {'version': FORECAST_VERSION, 'surge_4h': i, 'h1_momentum': i})
            signal = Signal(AS_OF, market, {}, True, AS_OF + 1800, forecast=forecast, score=80 - i)
            signals.append(signal)
            bars = {t: bar(t) for t in range(signal.entry, AS_OF + 4 * 3600, 900)}
            if i == 3:
                bars[signal.entry] = Candle(signal.entry, 100, 106, 99, 102, 10, 1000)
            labels[market] = bars
            outcomes[(AS_OF, market)] = outcome(bars, signal, 4, .05)
        result = forecast_comparison(signals, outcomes, labels, '4h_5pct', 4)
        for metric in result['rankings'].values():
            self.assertEqual(metric['labelled_opportunities'], 4)
        self.assertAlmostEqual(result['precision_delta_vs_surge_score'], 1 / 3)
        self.assertIsNone(result['precision_delta_95pct_day_bootstrap'])

    def test_drawdown_censors_a_position_only_after_valid_entry(self):
        signal = Signal(AS_OF, 'KRW-TEST', dict.fromkeys(WEIGHTS, .6), True, AS_OF + 1800)
        bars = {signal.entry: bar(signal.entry)}
        result = metrics([signal], {}, {signal.market: bars}, WEIGHTS, hours=4)
        self.assertEqual(result['unlabelled_signals'], 1)
        self.assertIsNone(result['max_drawdown'])
        self.assertIsNone(result['portfolio_entries'])

    def test_empty_archive_summary(self):
        result = summarize([], {}, AS_OF - 180 * 86400, AS_OF, mode='archived', markets=[])
        self.assertEqual(result['status'], 'insufficient_data')
        self.assertIsNone(result['splits']['holdout']['targets']['24h_50pct']['baseline']['ranking']['precision_at_k'])


class ScanTest(unittest.TestCase):
    def test_watch_lists_obey_eligibility_and_rank_each_target(self):
        def row(market, eligible, surge, direction):
            return {'market': market, 'signal_eligible': eligible, 'score': 42, 'price': 100,
                    'forecast': {'surge_4h': surge, 'net_up_4h': direction}}
        lists = watch_lists([row('KRW-A', True, 70, 20), row('KRW-B', True, 50, 80),
                             row('KRW-RISK', False, 100, 100)], 1)
        self.assertEqual(lists['surge_4h'][0]['market'], 'KRW-A')
        self.assertEqual(lists['net_up_4h'][0]['market'], 'KRW-B')

    def test_scan_outputs_and_history(self):
        timeframes = {frame.path: frame for frame in FRAMES.values()}

        class Client:
            def markets(self):
                return {m: {'korean_name': m, 'market_event': {'warning': False}}
                        for m in ('KRW-BTC', 'KRW-NEW')}

            def tickers(self):
                return {m: {'trade_price': 100} for m in self.markets()}

            def get(self, path, market, count, to=None, **params):
                if path == 'trades/ticks':
                    return []
                f = timeframes[path]
                end = int(utc(to).timestamp())
                times = [f.shift(end, -n) for n in range(1, (count if market == 'KRW-BTC' else 1) + 1)]
                return [wire(bar(t, volume=(f.shift(t, 1) - t) * 1000), market) for t in times]

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            store = Store(out / 'test.sqlite3')
            with contextlib.redirect_stdout(io.StringIO()):
                scan(Client(), store, out, AS_OF)
                scan(Client(), store, out, AS_OF)
            report = json.loads((out / 'surge_latest.json').read_text())
            self.assertEqual(report['market_count'], 2)
            self.assertEqual(report['forecast_watch']['status'], 'experimental_ranking')
            self.assertNotIn('KRW-NEW', [r['market'] for picks in report['forecast_watch']['rankings'].values()
                                        for r in picks])
            rows = {r['market']: r for r in json.loads((out / 'surge_all_scores.json').read_text())}
            self.assertIn('m5', rows['KRW-BTC']['timeframes'])
            self.assertFalse(rows['KRW-NEW']['signal_eligible'])
            self.assertEqual(store.db.execute('SELECT COUNT(*) FROM scores').fetchone()[0], 2)
            stored = store.db.execute("SELECT payload FROM scores WHERE market='KRW-BTC'").fetchone()
            self.assertEqual(json.loads(stored[0])['forecast']['version'], FORECAST_VERSION)
            self.assertTrue((out / 'surge_latest.md').is_file())
            self.assertTrue((out / 'backtest_summary.json').is_file())
            store.close()


if __name__ == '__main__':
    unittest.main()
