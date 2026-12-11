import unittest
from copy import deepcopy
from research.domestic_miss_ledger import audit,blockers
from research.test_domestic_fast import fixture,T
from research.domestic_fast import predict
from research.wallet_reaction import HORIZONS
class MissLedgerTests(unittest.TestCase):
    def setUp(self):
        self.p=predict(fixture(),T+50)
        self.o={m:{str(h):{"status":"observed","hit_5pct":True} for h in HORIZONS} for m in self.p["rows"]}
    def test_inventory_and_known_misses(self):
        a=audit(self.p,self.o)
        x=a["summary"]["900"]["domestic"]
        self.assertEqual(x["known_hits"],3)
        self.assertEqual(x["known_missed_hits"],2)
        self.assertEqual(x["outcomes_by_reason"]["positive"]["inventory:caution"],1)
        self.assertFalse(a["promotion_allowed"])
    def test_unknown_not_miss(self):
        self.o["USDT"]["900"]={"status":"unknown"}
        x=audit(self.p,self.o)["summary"]["900"]["domestic"]
        self.assertEqual(x["unknown_outcomes"],1)
        self.assertEqual(x["known_missed_hits"],1)
    def test_rule_rejected_and_overlapping(self):
        r=deepcopy(self.p["rows"]["NEW"])
        from research.domestic_fast import rules
        r["features"].update(return_15m=0,relative_observed_volume=1)
        r["signals"]=rules(r["features"]);r["alerts"]={k:v is True for k,v in r["signals"].items()}
        self.assertEqual(blockers(r,"domestic"),("rule_rejected",["failed:relative_volume","failed:return_15m"]))
    def test_missing_feature_and_tamper(self):
        r=deepcopy(self.p["rows"]["NEW"])
        from research.domestic_fast import rules
        r["features"]["quote_ratio"]=None
        r["signals"]=rules(r["features"]);r["alerts"]={k:v is True for k,v in r["signals"].items()}
        self.assertIn("unknown:quote_ratio",blockers(r,"accelerated")[1])
        r["alerts"]["accelerated"]=True
        with self.assertRaises(ValueError):blockers(r,"accelerated")
    def test_missing_outcome_rejected(self):
        del self.o["USDT"]
        with self.assertRaises(ValueError):audit(self.p,self.o)
if __name__=="__main__":unittest.main()
