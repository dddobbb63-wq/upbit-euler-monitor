import unittest
from research.price_delay_recall import evaluate
def row(m="KRW-MPLX",hit=True,a=True,b=False):
    return {"market":m,"frozen_at":9,"decision_at":10,"outcome_end":20,"hit":hit,"baseline_selected":a,"policy_selected":b}
class TestRecall(unittest.TestCase):
    def test_pair(self):
        x=evaluate([row(),row("KRW-BTC",True,False,True)],30)
        self.assertEqual(x["paired_known_positives"]["baseline_only_hit"],1)
        self.assertEqual(x["models"]["freshness_policy"]["known_recall"],.5)
    def test_unknown_bounds(self):
        x=evaluate([row(),row("KRW-BTC",None,False,True)],30)
        self.assertEqual(x["models"]["baseline"]["recall_lower"],.5)
        self.assertEqual(x["models"]["freshness_policy"]["recall_upper"],.5)
    def test_duplicate(self):
        with self.assertRaises(ValueError):evaluate([row(),row()],30)
    def test_unmatured(self):
        with self.assertRaises(ValueError):evaluate([row()],19)
    def test_empty(self):
        self.assertIsNone(evaluate([],30)["models"]["baseline"]["known_recall"])
    def test_late_freeze(self):
        with self.assertRaises(ValueError):evaluate([dict(row(),frozen_at=11)],30)
if __name__=="__main__":unittest.main()
