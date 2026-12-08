import unittest
from research.domestic_fast import capture_timing,timed_capture,STEP
from research.api_access_probe import summarize
from research.test_api_access_probe import MARKETS,QUOTES,NOW

T=21600*83100

class CaptureTimingTests(unittest.TestCase):
    def test_late_default_no_requests(self):
        s,t=timed_capture(clock=lambda:T+200,capture=lambda **kw:self.fail("late request"))
        self.assertEqual(s["calls"],0)
        self.assertEqual(t["status"],"late_start")
        self.assertTrue(t["missed_initial_cutoff"])

    def test_manual_next_cutoff(self):
        now=[T+200]
        def sleep(n):now[0]+=n
        def capture(**kw):
            self.assertEqual(int(now[0])//STEP*STEP,T+STEP)
            return {"cutoff":T+STEP,"capture_status":"collected"}
        s,t=timed_capture(True,clock=lambda:now[0],sleep=sleep,capture=capture)
        self.assertEqual(t["initial_cutoff"],T)
        self.assertEqual(s["cutoff"],T+STEP)
        self.assertTrue(t["missed_initial_cutoff"])

    def test_fixed_cohort_never_replaced(self):
        for cutoff in (T+5700,T+5700-STEP):
            self.assertEqual(capture_timing(cutoff+200,True)["status"],"late_start")

    def test_oversleep_no_requests(self):
        now=[T+200]
        def sleep(n):now[0]+=n+STEP
        s,t=timed_capture(True,clock=lambda:now[0],sleep=sleep,capture=lambda **kw:self.fail("wrong cutoff"))
        self.assertEqual(s["calls"],0)
        self.assertEqual(s["capture_status"],"late_start")

    def test_readable_alerts_no_stale_or_partial(self):
        from research.domestic_fast import readable_alerts,predict,MAX_LAG
        from research.test_domestic_fast import fixture,T as F
        p=predict(fixture(),F+50)
        rows=readable_alerts(p,F+50)
        self.assertEqual([r["market"] for r in rows],["KRW-NEW"])
        self.assertEqual(rows[0]["source_sha256"],p["source_sha256"])
        self.assertFalse(rows[0]["promotion_allowed"])
        self.assertEqual(readable_alerts(p,F+MAX_LAG+1),[])
        self.assertEqual(readable_alerts(dict(p,status="partial"),F+50),[])

    def test_row_level_age_and_invalid_json(self):
        import json
        r=summarize(MARKETS,[dict(QUOTES[0],trade_price=float("nan")),dict(QUOTES[1],timestamp=(NOW-121)*1000)],NOW)
        self.assertEqual([q["freshness"] for q in r["quote_rows"]],["invalid","stale"])
        self.assertIsNone(r["quote_rows"][0]["price"])
        self.assertEqual(r["quote_rows"][1]["age_seconds"],121)
        json.dumps(r,allow_nan=False)

if __name__=="__main__":unittest.main()
