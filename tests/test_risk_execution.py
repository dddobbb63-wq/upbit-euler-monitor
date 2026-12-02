import unittest
from surge.market import Candle
from surge.risk_execution import simulate,stop_plan,STEP,HORIZON
from surge.risk_comparison import scenarios,summarize
from surge.second_leg_replay import label

def bar(t,o=100,h=101,l=99,c=100):
    return Candle(t,o,h,l,c,100,10000)

def path():
    return {t:bar(t) for t in range(STEP,HORIZON,STEP)}

class RiskTests(unittest.TestCase):
    def test_stop_first_ambiguous(self):
        b=path();b[STEP]=bar(STEP,h=106,l=97)
        r=simulate(b,0,'fixed_2pct',{})
        self.assertEqual(r['reason'],'ambiguous_stop_first')
        self.assertFalse(r['target_hit'])
        self.assertLess(r['net_return'],-.02)

    def test_gap_stop_uses_open(self):
        b=path();b[2*STEP]=bar(2*STEP,o=90,h=92,l=89,c=91)
        r=simulate(b,0,'fixed_2pct',{})
        self.assertEqual(r['reason'],'gap_stop')
        self.assertLess(r['net_return'],-.10)

    def test_target_and_baseline_parity(self):
        b=path();b[STEP]=bar(STEP,h=106)
        r=simulate(b,0,'no_stop',{})
        self.assertEqual(r['net_return'],label(b,0)['net_return'])
        self.assertTrue(r['target_hit'])
        self.assertTrue(simulate(b,0,'fixed_2pct',{})['target_hit'])

    def test_missing_and_unavailable(self):
        b=path()
        self.assertEqual(simulate(b,0,'atr_2x',{})['status'],'unavailable')
        self.assertEqual(simulate(b,0,'support_buffer',{'support':120})['status'],'unavailable')
        del b[STEP*4]
        self.assertEqual(simulate(b,0,'fixed_2pct',{})['status'],'unknown')

    def test_predecision_atr_support(self):
        history=[bar(t) for t in range(-15*STEP,0,STEP)]
        p=stop_plan(history,{'trough_t':-2*STEP})
        self.assertEqual(p['atr_14'],2)
        self.assertEqual(p['support'],99)
        self.assertIsNone(stop_plan(history[-5:],{})['atr_14'])

    def test_paired_denominator(self):
        b=path();b[STEP]=bar(STEP,h=106,l=97)
        rows=[scenarios(b,0,[],{})]
        result=summarize(rows)
        self.assertEqual(result['policies']['fixed_2pct']['paired_count'],1)
        self.assertLess(result['policies']['fixed_2pct']['paired_delta'],0)
        self.assertEqual(result['policies']['atr_2x']['paired_count'],0)
        self.assertEqual(result['all_policy_common_count'],0)

if __name__=='__main__':unittest.main()
