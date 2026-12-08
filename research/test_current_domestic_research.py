import unittest
from research.current_domestic_research import report
from research.domestic_fast import predict,MAX_LAG
from research.test_domestic_fast import fixture,T

class CurrentResearchTests(unittest.TestCase):
    def receipt(self, p=None, pub=T+55, aid=1):
        return {"prediction":p or predict(fixture(),T+50),"publication":pub,"run_id":1,"artifact_id":aid}
    def test_current_ready(self):
        r=report([self.receipt()],T+60)
        self.assertEqual(r["status"],"current_research_only")
        self.assertEqual(r["alert_count"],1)
        self.assertEqual(r["alerts"][0]["market"],"KRW-NEW")
        self.assertFalse(r["promotion_allowed"])
    def test_stale_or_future_never_reused(self):
        self.assertIsNone(report([self.receipt()],T+300+60)["alert_count"])
        self.assertIsNone(report([self.receipt(pub=T+70)],T+60)["alert_count"])
        self.assertEqual(report([self.receipt()],T+MAX_LAG+1)["status"],"current_receipt_not_ready")
    def test_first_publication_partial_not_replaced(self):
        p=dict(predict(fixture(),T+50),status="partial")
        r=report([self.receipt(aid=2,pub=T+56),self.receipt(p,aid=1)],T+60)
        self.assertEqual(r["status"],"current_receipt_not_ready")
        self.assertIsNone(r["alert_count"])
        self.assertEqual(r["alerts"],[])
if __name__=="__main__":unittest.main()
