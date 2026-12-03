import unittest
from surge.close_location_replay import active,selection_delta,evaluate_market,MODELS
from surge.second_leg_replay import STEP,HORIZON,DELAY

def sample(loc):
    return {'turnover':2e6,'recent_return':.01,'hour_return':.01,
            'close_vs_base_high':.005,'up_closes':2,'close_location':loc,
            'base_range':.02,'base_return':.01,'relative_turnover':2.}

class CloseLocationTests(unittest.TestCase):
    def test_exact_boundaries(self):
        for x,n in [(0,1),(.3999,1),(.4,2),(.4999,2),(.5,3),(.5999,3),(.6,4)]:
            self.assertEqual(sum(active(sample(x)).values()),n)
    def test_protected_gates(self):
        for k,v in [('turnover',0),('recent_return',.03),('hour_return',.04),
                    ('up_closes',1),('base_range',.05),('relative_turnover',1.)]:
            f=sample(.8);f[k]=v
            self.assertFalse(any(active(f).values()))
        self.assertFalse(any(active(None).values()))
    def test_displacement_and_unknown(self):
        a={1:None,2:{'positive':True}}
        b={1:None,3:{'positive':False}}
        self.assertEqual(selection_delta(a,b),{'shared':[None],
                         'added':[{'positive':False}],'removed':[{'positive':True}]})
    def test_missing_data(self):
        c,o,e=evaluate_market({}, {},0,24*STEP+HORIZON+DELAY)
        self.assertEqual(c['grid'],1)
        self.assertEqual(c['ready'],0)
        self.assertEqual(e['unknown_grid'],1)
        self.assertTrue(all(not o[k] for k in MODELS))
if __name__=='__main__':unittest.main()
