import unittest
from research import price_model_context as c
from research import live_price as p
NOW=1800000000
def snap(price=55.6,when=NOW-1,received=NOW):
    return p.collect(["KRW-MPLX"],get=lambda *a,**k:[{"market":"KRW-MPLX","trade_price":price,"trade_timestamp":when*1000}],clock=lambda:received,sleep=lambda _:None)
def model(status="model_ready"):
    r={"market":"KRW-MPLX","source_rank":2,"score":60,"price_at_collection":57}
    return {"status":status,"watch_rankings":{"surge_4h":[r]},"historical_watch_rankings":{"surge_4h":[r]},"signals":[],"source_signal_count":0}
class TestContext(unittest.TestCase):
    def test_fresh_does_not_change_rank(self):
        a=c.fuse(model(),[("direct",snap(),None)],NOW)
        self.assertEqual(a["status"],"context_ready")
        self.assertEqual(a["rankings"]["surge_4h"][0]["source_rank"],2)
        self.assertAlmostEqual(a["rankings"]["surge_4h"][0]["price_drift_since_model"],55.6/57-1)
        self.assertIsNone(a["production_signal"])
    def test_stale_model_not_promoted(self):
        a=c.fuse(model("hold"),[("direct",snap(),None)],NOW)
        self.assertEqual(a["status"],"hold")
        self.assertEqual(a["fresh_quote_count"],1)
    def test_expired_receipt(self):
        a=c.fuse(model(),[("artifact",snap(),{})],NOW+91)
        self.assertIsNone(a["quotes"]["KRW-MPLX"]["current_price"])
        self.assertEqual(a["status"],"hold")
    def test_latest_trade_not_latest_receipt(self):
        a=c.choose("KRW-MPLX",[("a",snap(55,NOW-5,NOW),None),("b",snap(56,NOW-2,NOW-1),None)],NOW)
        self.assertEqual(a["current_price"],56)
    def test_same_trade_conflict(self):
        a=c.choose("KRW-MPLX",[("a",snap(55),None),("b",snap(56),None)],NOW)
        self.assertEqual(a["reason"],"same_trade_price_conflict")
    def test_missing_symbol(self):
        a=c.fuse(model(),[("a",snap(),None)],NOW,["KRW-BTC"])
        self.assertEqual(a["status"],"hold")
        self.assertEqual(a["fresh_quote_count"],1)
    def test_snapshot_verify(self):
        s=snap()
        self.assertEqual(c.verify_snapshot(s,NOW+1,NOW-1,NOW+2),s)
        s["fresh_count"]=0
        with self.assertRaises(ValueError):c.verify_snapshot(s,NOW+1,NOW-1,NOW+2)
    def test_future_publication(self):
        with self.assertRaises(ValueError):c.verify_snapshot(snap(),NOW+3,NOW-1,NOW+2)
    def test_invalid_row(self):
        s=snap();s["rows"]["KRW-MPLX"]["market"]="KRW-BTC"
        with self.assertRaises(ValueError):c.verify_snapshot(s,NOW+1,NOW-1,NOW+2)
    def test_audit_empty_is_unknown(self):
        a=c.audit([],NOW)
        self.assertIsNone(a["success_rate"]);self.assertIsNone(a["surge_miss_rate"])
    def test_audit_gaps(self):
        r=[{"event":"schedule","created_at":"2026-12-12T00:00:00Z","run_started_at":"2026-12-12T00:01:00Z","status":"completed","conclusion":"success"},
           {"event":"schedule","created_at":"2026-12-12T00:10:00Z","run_started_at":"2026-12-12T00:12:00Z","status":"completed","conclusion":"failure"}]
        a=c.audit(r,NOW)
        self.assertEqual(a["success_rate"],.5);self.assertEqual(a["max_creation_gap_seconds"],600)
        self.assertEqual(a["max_queue_seconds"],120);self.assertEqual(a["gaps_over_7min"],1)
    def test_reject_probe_or_rerun(self):
        r={"head_branch":"main","event":"schedule","run_attempt":1,"path":c.WORKFLOW,"repository":{"id":1},"head_repository":{"id":1},"head_sha":"a"*40}
        self.assertTrue(c.trusted(r,1,"main"))
        self.assertFalse(c.trusted(dict(r,event="pull_request"),1,"main"))
        self.assertFalse(c.trusted(dict(r,run_attempt=2),1,"main"))
    def test_issue_owner_and_push(self):
        r={"head_branch":"main","event":"issues","run_attempt":1,"path":c.WORKFLOW,"repository":{"id":1},"head_repository":{"id":1},"head_sha":"a"*40,"actor":{"id":2}}
        self.assertTrue(c.trusted(r,1,"main",2))
        self.assertFalse(c.trusted(r,1,"main",3))
        self.assertFalse(c.trusted(r,1,"main"))
        self.assertTrue(c.trusted(dict(r,event="push"),1,"main",2))
if __name__=="__main__":unittest.main()
