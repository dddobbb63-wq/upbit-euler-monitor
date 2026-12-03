import unittest

from surge.execution_screen import candidate_references, capture, screen
from surge.market import iso

T = 1_800_000
M = 'KRW-TEST'


def book(*, ask=100.1, bid=99.9, aq=20_000, bq=20_000, timestamp=T):
    return dict(market=M, level=0, timestamp=timestamp, orderbook_units=[
        dict(ask_price=ask,bid_price=bid,ask_size=aq,bid_size=bq),
        dict(ask_price=ask+1,bid_price=bid-1,ask_size=aq,bid_size=bq),
    ])


class PaperExecutionTest(unittest.TestCase):
    def test_liquid_quote_cost_and_fee(self):
        row = screen(M, book(), T, reference=100)
        expected = (1 - 99.9/100.1 * (1-.0005)/(1+.0005))*10000
        self.assertEqual(row['status'], 'paper_pass')
        self.assertAlmostEqual(row['round_trip_cost_bps'], expected)
        self.assertAlmostEqual(row['entry_vwap_krw'], 100.1)

    def test_sweeps_more_than_one_level_when_needed(self):
        row = screen(M, book(aq=3000,bq=3000), T, reference=100)
        self.assertGreater(row['entry_vwap_krw'], 100.1)
        self.assertLess(row['immediate_exit_vwap_krw'], 99.9)
        self.assertGreater(row['round_trip_cost_bps'], 100)
        self.assertEqual(row['status'], 'blocked')

    def test_distinguish_depth_spread_and_chase(self):
        self.assertIn('insufficient_ask_depth', screen(M, book(aq=5), T)['reasons'])
        self.assertIn('insufficient_bid_depth', screen(M, book(bq=5), T)['reasons'])
        self.assertIn('wide_spread', screen(M, book(ask=101), T)['reasons'])
        self.assertIn('price_already_moved', screen(M, book(), T, 96)['reasons'])
        self.assertEqual(screen('KRW-USDC', None, T)['status'], 'blocked')

    def test_deny_stale_future_crossed_or_duplicate_levels(self):
        dupe = book()
        dupe['orderbook_units'][1]['ask_price'] = dupe['orderbook_units'][0]['ask_price']
        for quote in (book(timestamp=T-5001),book(timestamp=T+1),book(ask=98),dupe):
            self.assertEqual(screen(M, quote, T)['status'], 'unknown')

    def test_batch_fails_closed_and_smoke_never_yields_paper_pass(self):
        def batch(*a, **k):
            self.assertEqual(k['markets'], M)
            return [book()]
        ok = capture({M:100,'KRW-MISSING':None}, now=lambda:T, get_book=batch)
        self.assertEqual(ok['paper_pass_markets'],[M])
        self.assertEqual(ok['rows'][1]['status'],'unknown')
        self.assertFalse(ok['live_alert_allowed'])
        dup = capture({M:100}, now=lambda:T, get_book=lambda *a,**k:[book(),book()])
        self.assertEqual(dup['rows'][0]['reasons'],['duplicate_book_response'])
        smoke = capture({M:None}, now=lambda:T, get_book=batch,require_reference=False)
        self.assertEqual(smoke['rows'][0]['status'],'quote_ok')
        self.assertEqual(smoke['paper_pass_markets'],[])

    def test_report_freshness_and_original_rank(self):
        report = {'as_of_utc':iso(T/1000-3600),'available_at_utc':iso(T/1000-10),
                  'forecast_watch':{'rankings':{'surge_4h':[{'market':M,'price':100}]}}}
        self.assertEqual(candidate_references(report,T),{M:100})
        with self.assertRaisesRegex(ValueError,'stale'):
            candidate_references(report,T+910000)
