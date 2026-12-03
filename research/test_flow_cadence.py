import unittest

from flow_cadence import compare_timing, summarize, triggered
from surge.cross_venue import Bar

T=1_800_000


def history(hit=True):
    ans={t:Bar(t,100,100,100,100,100,100) for t in range(T-3600,T+14400,300)}
    ans[T+300]=Bar(T+300,100,101,100,101,100,350)
    ans[T+600]=Bar(T+600,101,101,101,101,100,100)
    if hit:
        ans[T+1800]=Bar(T+1800,101,107,100,101,100,100)
    return ans


class CadenceTest(unittest.TestCase):
    def test_same_pool_measures_incremental_early_without_live_claim(self):
        row=compare_timing(history(),T+1)
        self.assertEqual(row['arms']['5']['status'],'early')
        self.assertEqual(row['arms']['15']['status'],'early')
        self.assertEqual(row['arms']['60']['status'],'missed_event')
        self.assertEqual(row['arms']['5']['lead_minutes_range'],[19.,24.])
        report=summarize([row])
        self.assertEqual(report['paired_vs_60m']['5']['incremental_early'],1)
        self.assertFalse(report['promotion_allowed'])

    def test_faster_can_add_false_alert(self):
        row=compare_timing(history(False),T+1)
        self.assertEqual(row['arms']['5']['status'],'false_alert')
        self.assertEqual(summarize([row])['paired_vs_60m']['5']['additional_false_alerts'],1)

    def test_no_future_bar_used_and_missing_not_negative(self):
        bars=history()
        self.assertFalse(triggered(bars,T+300))
        self.assertTrue(triggered(bars,T+600))
        bars.pop(T+1200)
        row=compare_timing(bars,T+1)
        self.assertEqual(row['arms']['5']['status'],'unknown')
        self.assertEqual(summarize([row])['common_known_opportunities'],0)

    def test_inside_hit_bar_is_not_credit(self):
        bars=history(False)
        bars[T+600]=Bar(T+600,100,106,100,100,100,100)
        row=compare_timing(bars,T+1)
        self.assertEqual(row['arms']['5']['status'],'ambiguous_within_hit_bar')
