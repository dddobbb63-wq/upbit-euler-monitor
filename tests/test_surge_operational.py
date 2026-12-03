import json
from pathlib import Path
import tempfile
import unittest

from surge.archive import acknowledge, backup, inspect, restore
from surge.backtest import (
    DAY, HOUR, STEP, Signal, archived_signals, first_open_after, outcome, random_control,
    run_stages, summarize,
)
from surge.forecast import DAY_TARGETS, FORECAST_VERSION, reversal_setup, reversal_watch, watch_lists
from surge.market import Candle, FRAMES, Store, Window, iso, utc, window
from surge.scoring import WEIGHTS, evaluate, market_warning

AS_OF = int(utc('2026-11-30T13:00:00Z').timestamp())
COMPONENTS = dict.fromkeys(WEIGHTS, .65)


def candle(t, price=100, volume=20_000_000, high=None, low=None):
    return Candle(t, price, high if high is not None else price + 1,
                  low if low is not None else price - 1, price, volume, price * volume)


def report_row(market='KRW-T', score=60, when=AS_OF + 1200):
    return {'market': market, 'score': score, 'components': COMPONENTS, 'signal_eligible': True,
            'signal': True, 'filters': {}, 'forecast': None, 'as_of_utc': iso(AS_OF),
            'available_at_utc': iso(when)}


class ScoringTest(unittest.TestCase):
    def test_market_designation_and_surveillance_are_separate(self):
        alerts = {'PRICE_FLUCTUATIONS': True, 'TRADING_VOLUME_SOARING': True,
                  'DEPOSIT_AMOUNT_SOARING': False}
        self.assertEqual(market_warning({'market_event': {'warning': False, 'caution': alerts}}),
                         (False, ['PRICE_FLUCTUATIONS', 'TRADING_VOLUME_SOARING']))
        self.assertEqual(market_warning({'market_warning': 'CAUTION'}), (True, []))
        self.assertEqual(market_warning({'market_warning': 'NONE'}), (False, []))
        self.assertEqual(market_warning({'market_event': {'caution': alerts}}),
                         (None, ['PRICE_FLUCTUATIONS', 'TRADING_VOLUME_SOARING']))

    def test_downtrend_penalty_and_market_alert_dont_veto_candidates(self):
        views = {}
        for name, frame in FRAMES.items():
            end = frame.floor(AS_OF)
            bars = [candle(frame.shift(end, -offset),
                           100 + (offset - 1) * 8 if name in ('week', 'month') else 100)
                    for offset in range(frame.count, 0, -1)]
            views[name] = window(frame, AS_OF, bars, [(bars[0].t, end)])
        surveillance = {'warning': False, 'caution': {'PRICE_FLUCTUATIONS': True}}
        observed = evaluate('KRW-REBOUND', views, views, AS_OF, {'market_event': surveillance})
        self.assertTrue(observed['signal_eligible'])
        self.assertEqual(observed['filters']['long_trend'], 'downtrend')
        self.assertGreater(observed['risk_penalty'], 0)
        self.assertLessEqual(observed['risk_penalty'], 15)
        self.assertAlmostEqual(observed['raw_score'] - observed['score'], observed['risk_penalty'])
        self.assertIn('market_alert:PRICE_FLUCTUATIONS', observed['risks'])
        self.assertEqual(observed['market_alerts'], ['PRICE_FLUCTUATIONS'])
        flagged = evaluate('KRW-REBOUND', views, views, AS_OF, {'market_event': dict(surveillance, warning=True)})
        self.assertFalse(flagged['signal_eligible'])
        for market in ('KRW-USDC', 'KRW-USDT', 'KRW-XAUT'):
            with self.subTest(market=market):
                pegged = evaluate(market, views, views, AS_OF, {'market_event': surveillance})
                self.assertFalse(pegged['signal_eligible'])
                self.assertFalse(pegged['replay_eligible_without_warning'])
                self.assertFalse(pegged['signal'])
                self.assertEqual(pegged['filters']['market_type'], 'pegged_asset')
                self.assertIn('market_type:pegged_asset', pegged['risks'])
                self.assertEqual(pegged['score'], observed['score'])
                self.assertIsNotNone(pegged['forecast'])
                self.assertFalse(any(watch_lists([pegged], 1).values()))


    def test_reversal_requires_old_drawdown_stable_base_and_reclaim(self):
        weeks = [candle(i * 7 * DAY, 160 if i < 18 else 98) for i in range(30)]
        months = [candle(i * 30 * DAY, 170 if i < 5 else 100) for i in range(8)]
        days = [candle(i * DAY, 99 if i < 25 else 101) for i in range(35)]
        views = {name: Window(bars, {}) for name, bars in (('week', weeks), ('month', months), ('day', days))}
        hour = {'close': 103, 'vwap20': 101, 'return_1': .01, 'cmf': .12, 'rvol20': 1.5,
                'btc_relative_strength': .015}
        setup = reversal_setup(views, {'h1': hour, 'm15': {}})
        self.assertGreater(setup['score'], 0)
        self.assertIn('vwap_reclaim', setup['confirmations'])
        self.assertIsNone(reversal_setup(views, {'h1': dict(hour, return_1=-.01), 'm15': {}}))
        days[-1] = candle(days[-1].t, price=101, low=85)
        self.assertIsNone(reversal_setup(views, {'h1': hour, 'm15': {}}))

    def test_forecast_objectives_and_reversal_have_distinct_rankings(self):
        rows = [
            {'market': 'KRW-A', 'score': 40, 'price': 99, 'signal_eligible': True, 'risk_score': 75,
             'forecast': {'24h_10pct': 75, '24h_50pct': 35}, 'reversal': {'score': 90}},
            {'market': 'KRW-B', 'score': 45, 'price': 100, 'signal_eligible': True, 'risk_score': 20,
             'forecast': {'24h_10pct': 55, '24h_50pct': 95}, 'reversal': {'score': 50}},
            {'market': 'KRW-WARNING', 'score': 99, 'price': 1, 'signal_eligible': False, 'risk_score': 0,
             'forecast': dict.fromkeys(DAY_TARGETS, 100), 'reversal': {'score': 100}},
        ]
        lists = watch_lists(rows, 1)
        self.assertTrue(set(DAY_TARGETS) <= lists.keys())
        self.assertEqual(lists['24h_10pct'][0]['market'], 'KRW-A')
        self.assertEqual(lists['24h_50pct'][0]['market'], 'KRW-B')
        self.assertEqual(reversal_watch(rows, 1)[0]['market'], 'KRW-A')


class PublicationTest(unittest.TestCase):
    def test_exact_and_fractional_publication_select_strictly_later_bar(self):
        self.assertEqual(first_open_after(AS_OF), AS_OF + STEP)
        self.assertEqual(first_open_after(AS_OF + .2), AS_OF + STEP)
        published = AS_OF + 30 * 60 + 15.5
        entry = first_open_after(published)
        signal = Signal(AS_OF, 'KRW-T', COMPONENTS, True, entry, published_at=published)
        last_end = int((published + HOUR) // STEP) * STEP
        bars = {t: candle(t) for t in range(entry, last_end, STEP)}
        bars[entry - STEP] = candle(entry - STEP, price=50, high=130)
        bars[last_end] = candle(last_end, high=130)
        self.assertFalse(outcome(bars, signal, 1, .05).hit)
        bars[last_end - STEP] = candle(last_end - STEP, high=106)
        self.assertTrue(outcome(bars, signal, 1, .05).hit)
        self.assertEqual(outcome(bars, signal, 1, .05).exit, last_end)
        stale = Signal(AS_OF, 'KRW-T', COMPONENTS, True, entry - STEP, published_at=published)
        self.assertIsNone(outcome(bars, stale, 1, .05))

    def test_archived_replay_uses_only_first_acknowledged_edition(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'report.json'
            db_path = root / 'history.sqlite3'
            store = Store(db_path)
            store.save_scores(AS_OF, [report_row(score=55), report_row('KRW-ONLY-STAGED')])
            self.assertEqual(archived_signals(store, AS_OF, AS_OF + DAY), [])
            source.write_text(json.dumps([report_row(score=66)]))
            early = utc(iso(AS_OF + 1199))
            with self.assertRaisesRegex(ValueError, 'predates'):
                acknowledge(db_path, source, 'artifact', '101', early)
            t = utc(iso(AS_OF + 1800))
            self.assertTrue(acknowledge(db_path, source, 'artifact', '101', t))
            store.save_scores(AS_OF, [report_row('KRW-LATER-STAGED')])
            source.write_text(json.dumps([report_row(score=90)]))
            self.assertFalse(acknowledge(db_path, source, 'artifact', '102', t))
            recorded = archived_signals(store, AS_OF, AS_OF + DAY)
            self.assertEqual([(s.market, s.score, s.entry, s.publication_source) for s in recorded],
                             [('KRW-T', 66, AS_OF + 2700, 'artifact')])
            store.close()

    def test_split_purges_actual_publication_horizon(self):
        start, end = AS_OF, AS_OF + 180 * DAY
        boundary = start + 108 * DAY
        decision = boundary - DAY - HOUR
        delayed = boundary - DAY + HOUR
        signal = Signal(decision, 'KRW-T', COMPONENTS, True, first_open_after(delayed),
                        published_at=delayed, publication_source='artifact')
        result = summarize([signal], {}, start, end, mode='archived', markets=['KRW-T'])
        self.assertEqual(result['publication_sources'], {'artifact': 1})
        self.assertEqual(result['splits']['development']['targets']['24h_10pct']['baseline']
                         ['ranking']['opportunities'], 0)


class RecoveryTest(unittest.TestCase):
    def test_wal_backup_restores_scores_acknowledgement_and_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = Store(root / 'live.sqlite3')
            store.record_publication(AS_OF, [report_row()], iso(AS_OF + 1300), 'git_push', 'commit')
            info = backup(root / 'live.sqlite3', root / 'bundle', 'branch-test')
            self.assertEqual(info['score_rows'], 1)
            self.assertEqual(info['latest_publication_utc'], iso(AS_OF + 1300))
            with self.assertRaisesRegex(ValueError, 'scope'):
                restore(root / 'bundle', root / 'other.sqlite3', 'branch-other')
            restore(root / 'bundle', root / 'other.sqlite3', 'branch-test')
            self.assertEqual(inspect(root / 'other.sqlite3')['score_rows'], 1)
            with self.assertRaises(FileExistsError):
                restore(root / 'bundle', root / 'other.sqlite3', 'branch-test')
            store.close()

    def test_checksum_failure_does_not_replace_current_database(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            existing = root / 'existing.sqlite3'
            store = Store(existing)
            store.save_scores(AS_OF, [report_row()])
            store.close()
            bundle = root / 'bundle'
            backup(existing, bundle, 'branch-test')
            with (bundle / 'history.sqlite3').open('ab') as stream:
                stream.write(b'unexpected data')
            with self.assertRaisesRegex(ValueError, 'checksum'):
                restore(bundle, existing, 'branch-test', replace=True)
            self.assertEqual(inspect(existing)['score_rows'], 1)


class BenchmarkTest(unittest.TestCase):
    def test_random_control_uses_same_hours_and_budget(self):
        markets = ['KRW-A', 'KRW-B', 'KRW-C', 'KRW-D']
        all_signals = [Signal(t, m, COMPONENTS, True, t + STEP) for t in (AS_OF, AS_OF + HOUR) for m in markets]
        successes = {s.market: outcome({s.entry: candle(s.entry, high=106)}, s, 1, .05)
                     for s in all_signals[:1]}
        draws_a, result_a = random_control(all_signals, all_signals[:2], {(AS_OF, 'KRW-A'): successes['KRW-A']})
        draws_b, result_b = random_control(list(reversed(all_signals)), all_signals[:2],
                                           {(AS_OF, 'KRW-A'): successes['KRW-A']})
        self.assertEqual(draws_a, draws_b)
        self.assertEqual(result_a, result_b)
        self.assertEqual(len({s.market for s in draws_a}), 2)
        self.assertEqual({s.t for s in draws_a}, {AS_OF})
        self.assertEqual(result_a['expected_hits'], .5)
        self.assertEqual(result_a['expected_labelled'], .5)

    def test_stage_sizes_must_match_ordered_cohort(self):
        with self.assertRaisesRegex(ValueError, 'Stage sizes'):
            run_stages(None, AS_OF, 180, ['KRW-A', 'KRW-B', 'KRW-A'], [1, 3])

    def test_all_daily_objectives_have_random_and_reversal_comparisons(self):
        result = summarize([], {}, AS_OF - 180 * DAY, AS_OF, mode='archived', markets=[])
        targets = result['splits']['holdout']['targets']
        for key in DAY_TARGETS:
            self.assertEqual(targets[key]['forecast_comparison']['feature_version'], FORECAST_VERSION)
            self.assertIn('uniform_random', targets[key]['forecast_comparison']['rankings'])
            self.assertIsNone(targets[key]['reversal_comparison']['random_expectation']['expected_precision'])


if __name__ == '__main__':
    unittest.main()
