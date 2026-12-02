import unittest
from types import SimpleNamespace
from surge.evaluation_core import evaluate_path,net_return,next_open
from surge.backtest import Signal,outcome
from surge.second_leg_replay import label,STEP,HORIZON


def bar(o=100,h=101,l=99,c=100):
    return SimpleNamespace(open=o,high=h,low=l,close=c)


class EvaluationCoreTests(unittest.TestCase):
    def test_gap_after_hit_policy(self):
        bars={300:bar(h=106)}
        a=evaluate_path(bars,0,300,900,300,.05,missing_policy='until_exit')
        self.assertTrue(a.hit)
        self.assertEqual(a.exit,600)
        self.assertAlmostEqual(a.net_return,net_return(100,105))
        self.assertIsNone(evaluate_path(bars,0,300,900,300,.05,missing_policy='full_horizon'))

    def test_gap_before_hit_unknown(self):
        bars={300:bar(),900:bar(h=110)}
        for policy in ('until_exit','full_horizon'):
            self.assertIsNone(evaluate_path(bars,0,300,1200,300,.05,missing_policy=policy))

    def test_next_open_no_future_leakage(self):
        self.assertEqual(next_open(300,300),600)
        self.assertEqual(next_open(299.9,300),300)
        self.assertIsNone(evaluate_path({300:bar(h=110)},300,300,900,300,.05,missing_policy='until_exit'))

    def test_same_complete_path(self):
        bars={300:bar(),600:bar(h=106,l=96,c=104)}
        a=evaluate_path(bars,0,300,900,300,.05,missing_policy='until_exit')
        b=evaluate_path(bars,0,300,900,300,.05,missing_policy='full_horizon')
        self.assertEqual(a,b)
        self.assertAlmostEqual(a.mae,-.04)
        self.assertAlmostEqual(a.mfe,.06)

    def test_timeout_and_net_up(self):
        bars={300:bar(c=99),600:bar(c=99)}
        a=evaluate_path(bars,0,300,900,300,None,missing_policy='until_exit')
        self.assertFalse(a.hit)
        self.assertAlmostEqual(a.net_return,net_return(100,99))

    def test_legacy_adapter(self):
        signal=Signal(0,'KRW-TST',{},True,900)
        a=outcome({900:bar(h=106)},signal,4,.05)
        self.assertTrue(a.hit)
        self.assertEqual(a.exit,1800)
        self.assertIsNone(label({STEP:bar(h=106)},0))
        self.assertTrue(label({STEP:bar(h=106)},0,missing_policy='until_exit')['positive'])

    def test_missing_low_and_invalid_policy(self):
        b=SimpleNamespace(open=100,high=106,close=104)
        self.assertIsNone(evaluate_path({300:b},0,300,900,300,.05,missing_policy='until_exit').mae)
        with self.assertRaises(ValueError):
            evaluate_path({},0,300,900,300,.05,missing_policy='bad')

if __name__=='__main__':unittest.main()
