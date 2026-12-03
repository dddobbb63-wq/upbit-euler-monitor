import unittest
from surge.market import Candle
from surge.native15_replay import evaluate_market,covered,STRATEGIES
from surge.second_leg_replay import STEP,HORIZON,DELAY

class NativeReplayTests(unittest.TestCase):
    def test_observed_coverage(self):
        rows=[Candle(0,100,101,99,100,1,100),Candle(300,100,101,99,100,1,100)]
        self.assertEqual(set(covered(rows,[(0,300)],300)),{0})
    def test_sparse_native_ready_without_fabrication(self):
        raw={};parents={}
        for i in range(8):
            t=i*900;o=100 if i<6 else 100+(i-6)*.3;c=o if i<6 else o+.3
            h=max(o,c)+.05;l=min(o,c)-.05;q=1e6 if i<6 else 4e6
            parents[t]=Candle(t,o,h,l,c,10,q)
            raw[t+300]=Candle(t+300,o,h,l,c,10,q)
        end=7200+HORIZON+DELAY
        counts,results,events=evaluate_market(raw,parents,{},0,end)
        self.assertEqual(counts['grid'],1)
        self.assertEqual(counts['strict5_ready'],0)
        self.assertEqual(counts['native15_ready'],1)
        self.assertEqual(results['native15'],[None])
        self.assertEqual(events['unknown_grid'],1)
        self.assertEqual(len(raw),8)
    def test_missing_parent_not_ready(self):
        end=7200+HORIZON+DELAY
        counts,results,events=evaluate_market({}, {}, {},0,end)
        self.assertEqual(counts['native15_ready'],0)
        self.assertTrue(all(not results[k] for k in STRATEGIES))
        self.assertEqual(events['known_events'],0)
if __name__=='__main__':unittest.main()
