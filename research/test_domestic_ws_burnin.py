import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from research.domestic_ws_burnin import evidence,record,summarize,SLOT
from research.domestic_ws_reconcile import reconcile
from research.test_domestic_ws_reconcile import inputs
from surge.integrated_shadow import digest

class BurninTests(unittest.TestCase):
    def test_complete_and_mismatch(self):
        s,r=inputs();t=s["cutoff"]
        p=dict(reconcile(s,r,t+50),status="compared")
        a=evidence(p,s,r,t+50)
        self.assertEqual(a["status"],"pass")
        s["bars"]["KRW-NEW"][-1]["q"]+=100
        p=dict(reconcile(s,r,t+50),status="compared")
        a=evidence(p,s,r,t+50)
        self.assertEqual(a["status"],"degraded")
        self.assertIn("bar_discrepancy",a["reasons"])
        self.assertEqual(a["discrepancies"][0]["market"],"KRW-NEW")
    def test_missing_and_warmup(self):
        s,r=inputs();t=s["cutoff"];s["epoch"]=t-300
        a=evidence(dict(reconcile(s,r,t+50),status="compared"),s,r,t+50)
        self.assertIn("stream_warmup_incomplete",a["reasons"])
    def test_no_overwrite_and_missing_slots(self):
        t=1800*1000000
        with TemporaryDirectory() as d:
            for k in range(48):
                cutoff=t-k*SLOT
                body={"mode":"local_ws_burnin_v1","cutoff":cutoff,"observed_at":cutoff+60,
                      "status":"pass","reasons":[],"promotion_allowed":False,
                      "strict_window_pass":True,"stream_epoch":cutoff-7200,
                      "stream_sha256":"a"*64,"rest_sha256":"b"*64,
                      "counts":{"markets":3,"common_bars":72,"matched_bars":72,"mismatch_bars":0,
                                "comparable_markets":3,"full_window_matched_markets":3,"eligible":2}}
                row=dict(body,sha256=digest(body))
                record(d,row)
            with self.assertRaises(FileExistsError):record(d,row)
            out=summarize(d,t+241)
            self.assertEqual(out["windows"]["24"]["passed"],48)
            self.assertEqual(out["windows"]["72"]["missing"],96)
            self.assertEqual(out["windows"]["72"]["status"],"unverified")
            (Path(d)/(str(t)+".json")).write_text("{}")
            self.assertEqual(summarize(d,t+241)["windows"]["24"]["degraded"],1)

    def test_pass_label_without_strict_evidence_is_degraded(self):
        t=1800*1000000
        with TemporaryDirectory() as d:
            body={"mode":"local_ws_burnin_v1","cutoff":t,"observed_at":t+60,
                  "status":"pass","reasons":[],"promotion_allowed":False}
            record(d,dict(body,sha256=digest(body)))
            out=summarize(d,t+241)
            self.assertEqual(out["windows"]["24"]["passed"],0)
            self.assertEqual(out["windows"]["24"]["degraded"],1)

if __name__=="__main__":unittest.main()
