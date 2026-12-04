import unittest
from unittest.mock import patch
from research.coinbase_forward import (
    ASSETS,VENUES,MAX_CALLS,MODE,STEP,HORIZON,predict,validate,grade,summarize,candle_req,list_req
)
T=36000
def snapshot():
    def missing(req):
        return dict(zip(("venue","path","params"),req),status="unavailable")
    return {"cutoff":T,"calls":2,"halted":{},
            "listings":{v:missing(list_req(v)) for v in VENUES},
            "rows":{a:{v:missing(candle_req(a,v,T)) for v in VENUES} for a in ASSETS}}

class CoinbaseForward(unittest.TestCase):
    def test_missing_is_unknown(self):
        p=predict(snapshot(),T+60)
        self.assertEqual(p["mode"],MODE)
        self.assertTrue(all(r["baseline"] is None and r["coinbase_confirmation"] is None for r in p["rows"].values()))
        self.assertFalse(p["promotion_allowed"])
    def test_receipt_reproduction_and_timing(self):
        s=snapshot();p=predict(s,T+60)
        validate(s,p,T+90,T+100)
        with self.assertRaises(ValueError):validate(s,p,T+59,T+100)
        with self.assertRaises(ValueError):validate(s,p,T+601,T+602)
        p["rows"][ASSETS[0]]["baseline"]=True
        with self.assertRaises(ValueError):validate(s,p,T+90,T+100)
    def test_request_mismatch(self):
        s=snapshot();s["rows"][ASSETS[0]]["coinbase"]["path"]="/wrong"
        with self.assertRaises(ValueError):predict(s,T+60)
    def test_budget(self):
        s=snapshot();s["calls"]=MAX_CALLS+1
        with self.assertRaises(ValueError):predict(s,T+60)
    def test_common_support_and_missing_labels(self):
        p={"rows":{"A":{"baseline":True,"coinbase_confirmation":True},
                   "B":{"baseline":True,"coinbase_confirmation":False},
                   "C":{"baseline":True,"coinbase_confirmation":None},
                   "D":{"baseline":False,"coinbase_confirmation":True}}}
        r=summarize(p,{"A":"positive","B":"unknown","C":"negative"})
        self.assertEqual(r["baseline_all"]["count"],3)
        self.assertEqual(r["common_support"]["precision_bounds"],[.5,1.])
        self.assertEqual(r["confirmed"]["positive"],1)
        self.assertEqual(r["external_unknown"]["negative"],1)
        with self.assertRaises(ValueError):summarize(p,{"A":"positive"})
    def test_pending_never_fetches(self):
        with patch("research.coinbase_forward.time.sleep"):
            def fail(*args):self.fail("premature outcome request")
            with self.assertRaises(ValueError):grade({"rows":{}},T,T+HORIZON,fetch=fail)
    def test_grades_all_baseline_not_only_confirmed(self):
        p={"rows":{a:{"baseline":True,"coinbase_confirmation":state} for a,state in zip(ASSETS,(True,False,None))}}
        calls=[]
        def fetch(v,m,start,end):
            calls.append(m);return {}
        with patch("research.coinbase_forward.time.sleep"),patch("research.coinbase_forward.evaluate_path",return_value=None):
            r=grade(p,T+60,T+60+HORIZON+60,fetch=fetch)
        self.assertEqual(len(calls),3)
        self.assertEqual(r["groups"]["baseline_all"]["unknown"],3)

if __name__=="__main__":unittest.main()
