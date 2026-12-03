import unittest

from flow_delay import minute_opens,replay_delay,summarize
from surge.cross_venue import Bar,iso

T=1_800_000

def fixture(exit_price=105):
    opens={T+60:100,T+120:100,T+240:101,T+360:105}
    close=T+14400-300
    return opens,{close:Bar(close,100,108,99,exit_price,40,4000)}


class DelayTest(unittest.TestCase):
    def test_uses_distinct_entries_and_commonly_timed_exit(self):
        r=replay_delay(*fixture(),T+1)
        self.assertEqual([r[k]['modeled_entry_at'] for k in ('1','3','5')],[T+120,T+240,T+360])
        self.assertGreater(r['1']['net_return'],r['3']['net_return'])
        self.assertEqual(r['1']['exit_price'],r['3']['exit_price'])
        self.assertEqual(r['5']['status'],'skipped_chase')
        self.assertFalse(r['1']['execution_confirmed'])
        s=summarize([r])
        self.assertEqual(s['paired_vs_1min']['5']['count'],1)
        self.assertEqual(s['paired_vs_1min']['5']['mean_policy_net_return_delta'],-r['1']['net_return'])

    def test_gaps_not_cash_or_negative(self):
        o,b=fixture();o.pop(T+240)
        r=replay_delay(o,b,T+1)
        self.assertEqual(r['3']['status'],'unknown')
        self.assertEqual(summarize([r])['paired_vs_1min']['3']['count'],0)
        self.assertEqual(replay_delay(o,{},T+1)['1']['reason'],'common_exit_missing')

    def test_minute_feed_requires_identity_and_unique_aligned_bars(self):
        b=dict(market='KRW-P',candle_date_time_utc=iso(T+120),opening_price=100,candle_acc_trade_volume=1)
        getter=lambda *a,**k:[b]
        self.assertEqual(minute_opens('upbit','KRW-P',T+1,getter=getter),{T+120:100})
        with self.assertRaisesRegex(ValueError,'market'):
            minute_opens('upbit','KRW-Q',T+1,getter=getter)
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            minute_opens('upbit','KRW-P',T+1,getter=lambda *a,**k:[b,b])
