import unittest
from surge.market import Candle
from surge.second_leg_replay import HORIZON,STEP
from research.sparse_label_audit import observed_outcome,summarize,verified_hours

T=36000
ENTRY=T+STEP
END=T+HORIZON
HOURS=set(range(T,END,3600))
def bar(t,o=100,h=101,c=100):
    return Candle(t,o,h,99,c,1,100)
class SparseLabelTests(unittest.TestCase):
    def test_reconciled_hit_without_synthetic_candles(self):
        raw={ENTRY:bar(ENTRY),ENTRY+900:bar(ENTRY+900,h=106)}
        x=observed_outcome(raw,HOURS,T)
        self.assertTrue(x['positive'])
        self.assertEqual(x['exit'],ENTRY+1200)
        self.assertGreater(x['net_return'],0)
        self.assertEqual(len(raw),2)
    def test_missing_entry_or_parent_is_unknown(self):
        raw={ENTRY+300:bar(ENTRY+300,h=106)}
        self.assertEqual(observed_outcome(raw,HOURS,T)['status'],'entry_missing')
        raw[ENTRY]=bar(ENTRY)
        self.assertIsNone(observed_outcome(raw,HOURS-{T},T)['positive'])
    def test_no_hit_distinct_from_return_missing(self):
        raw={ENTRY:bar(ENTRY)}
        x=observed_outcome(raw,HOURS,T)
        self.assertFalse(x['positive'])
        self.assertIsNone(x['net_return'])
        raw[END-STEP]=bar(END-STEP,c=101)
        y=observed_outcome(raw,HOURS,T)
        self.assertFalse(y['positive'])
        self.assertIsNotNone(y['net_return'])
        s=summarize([x,y])
        self.assertEqual(s['event_coverage'],1)
        self.assertEqual(s['return_coverage'],.5)
    def test_post_horizon_high_not_used(self):
        raw={ENTRY:bar(ENTRY),END:bar(END,h=120)}
        self.assertFalse(observed_outcome(raw,HOURS,T)['positive'])
    def test_parent_reconciliation(self):
        raw={T:bar(T),T+600:bar(T+600)}
        p=Candle(T,100,101,99,100,2,200)
        self.assertEqual(verified_hours(raw,{T:p},{T}),{T})
        self.assertEqual(verified_hours(raw,{T:Candle(T,100,101,99,100,3,200)},{T}),set())
if __name__=='__main__':unittest.main()
