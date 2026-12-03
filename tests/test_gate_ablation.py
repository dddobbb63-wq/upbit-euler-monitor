import unittest
from surge.gate_ablation import decisions_for,REMOVABLE,MODELS,evaluate_market
from surge.prebreakout import flags
from surge.market import Candle
from surge.second_leg_replay import STEP,DELAY,HORIZON

def sample():
    return {'turnover':2e6,'recent_return':.01,'hour_return':.01,
            'close_vs_base_high':.005,'up_closes':3,'close_location':.9,
            'base_range':.02,'base_return':.01,'relative_turnover':2.,'acceleration':2.}

class GateTests(unittest.TestCase):
    def test_parity_and_single_removal(self):
        for k,x in [('up_closes',1),('close_location',.5),('base_range',.05),
                    ('base_return',.03),('relative_turnover',1.2)]:
            f=sample();f[k]=x
            active,failed=decisions_for(f)
            self.assertEqual(failed,(k,))
            self.assertEqual(active['baseline'],flags(f)['compression'])
            self.assertEqual([m for m,v in active.items() if v],['without_'+k])
    def test_protected_guards(self):
        for k,x in [('turnover',1),('recent_return',.1),('hour_return',.1),('close_vs_base_high',.1)]:
            f=sample();f[k]=x
            self.assertFalse(any(decisions_for(f)[0].values()))
    def test_multiple_failures_never_bypassed(self):
        f=sample();f.update(up_closes=0,close_location=.1)
        self.assertFalse(any(decisions_for(f)[0].values()))
        self.assertFalse(any(decisions_for(None)[0].values()))
        self.assertTrue(all(decisions_for(sample())[0].values()))
    def test_unready_grid_unknown(self):
        c,f,s,co,o,e=evaluate_market({}, {},0,24*STEP+HORIZON+DELAY)
        self.assertEqual(c['grid'],1)
        self.assertEqual(c['ready'],0)
        self.assertEqual(e['unknown_grid'],1)
        self.assertTrue(all(not o[k] for k in MODELS))
if __name__=='__main__':unittest.main()
