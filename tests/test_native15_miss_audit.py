import unittest
from surge.native15_miss_audit import reason,attribute,STRATEGIES
from surge.native15_replay import evaluate_market
from surge.market import Candle
from surge.second_leg_replay import STEP,HORIZON,DELAY

class MissAuditTests(unittest.TestCase):
    def test_priority(self):
        self.assertEqual(reason({'selected','cooldown'}),'early_captured')
        self.assertEqual(reason({'cooldown','condition_rejected'}),'cooldown')
        self.assertEqual(reason({'condition_rejected','unready'}),'condition_rejected')
        self.assertEqual(reason({'unready'}),'unready')
        self.assertEqual(reason(set()),'no_early_positive_on_grid')
    def test_observed_event_attribution(self):
        bars={t:Candle(t,100,106 if t==1800 else 100,100,100,1,100)
              for t in range(0,HORIZON+DELAY+STEP,STEP)}
        trace=dict(zip(STRATEGIES,({0:'selected'},{0:'cooldown'},{0:'unready'})))
        r=attribute(bars,range(0,STEP,STEP),trace)
        self.assertEqual(r[STRATEGIES[0]],{'early_captured':1})
        self.assertEqual(r[STRATEGIES[1]],{'cooldown':1})
        self.assertEqual(r[STRATEGIES[2]],{'unready':1})
    def test_unknown_not_event(self):
        r=attribute({},range(0,STEP,STEP),{k:{0:'selected'} for k in STRATEGIES})
        self.assertTrue(all(not v for v in r.values()))
    def test_trace_does_not_change_evaluation(self):
        t=24*STEP+HORIZON+DELAY
        trace={k:{} for k in STRATEGIES}
        self.assertEqual(evaluate_market({}, {}, {},0,t),evaluate_market({}, {}, {},0,t,trace))
        self.assertTrue(all(v=={24*STEP:'unready'} for v in trace.values()))
if __name__=='__main__':unittest.main()
