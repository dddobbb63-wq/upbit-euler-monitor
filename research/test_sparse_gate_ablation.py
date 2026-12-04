import unittest
from research.sparse_gate_ablation import decisions,select,delta,MODELS
from surge.second_leg_replay import HOUR

def feature(**kw):
    return dict({'turnover':2e6,'recent_return':.01,'hour_return':.01,
                 'close_vs_base_high':0,'up_closes':2,'close_location':.6,
                 'base_range':.02,'base_return':.01,'relative_turnover':2},**kw)
class SparseGateTests(unittest.TestCase):
    def test_original_and_one_gate(self):
        self.assertTrue(all(decisions(feature())[0].values()))
        flags,failed=decisions(feature(up_closes=1))
        self.assertEqual(failed,['up_closes'])
        self.assertFalse(flags['original'])
        self.assertTrue(flags['without_up_closes'])
        self.assertFalse(flags['without_close_location'])
    def test_protected_guards_and_multiple_failures(self):
        for f in (feature(turnover=999999),feature(recent_return=.03),
                  feature(hour_return=.04),feature(close_vs_base_high=.02),
                  feature(relative_turnover=1.4),feature(up_closes=1,base_range=.06)):
            self.assertFalse(any(decisions(f)[0].values()))
    def test_close_threshold_matches_fixed_original(self):
        self.assertTrue(decisions(feature(close_location=.4))[0]['original'])
        self.assertFalse(decisions(feature(close_location=.39))[0]['original'])
        self.assertTrue(decisions(feature(close_location=.39))[0]['without_close_location'])
    def test_independent_cooldown(self):
        a=decisions(feature(up_closes=1))[0];b=decisions(feature())[0]
        s=select([(2*HOUR,a),(3*HOUR,b),(7*HOUR,b)],0)
        self.assertEqual(s['original'],[3*HOUR])
        self.assertEqual(s['without_up_closes'],[2*HOUR,7*HOUR])
        with self.assertRaises(ValueError):select([(HOUR,a),(HOUR,b)],0)
    def test_unknown_displacement(self):
        outcomes={1:{'positive':True},2:{'positive':None},3:{'positive':False}}
        r=delta([1,2],[2,3],outcomes)
        self.assertEqual(r['shared'],[outcomes[2]])
        self.assertEqual(r['added'],[outcomes[3]])
        self.assertEqual(r['removed'],[outcomes[1]])
if __name__=='__main__':unittest.main()
