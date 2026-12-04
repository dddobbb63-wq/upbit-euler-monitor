import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.family_auto import trusted,select,BoundedFetch,aggregate,evaluate,MAX_CALLS,WORKFLOW

T=36000
def receipt(i,pub,cutoff=None):
    return {"run_id":i,"artifact_id":i,"publication":pub,
            "prediction":{"cutoff":int(pub//300)*300 if cutoff is None else cutoff,"rows":{},"wallet_prediction":{}}}
class FamilyAuto(unittest.TestCase):
    def test_trust(self):
        r={"id":1,"conclusion":"success","event":"schedule","run_attempt":1,"head_branch":"main",
           "repository":{"id":2},"head_repository":{"id":2},"path":WORKFLOW+"@main"}
        self.assertTrue(trusted(r,2,"main",9))
        for k,v in (("event","pull_request"),("run_attempt",2),("head_branch","dev"),("head_repository",{"id":3})):
            self.assertFalse(trusted(dict(r,**{k:v}),2,"main",9))
        self.assertFalse(trusted(r,2,"main",1))
    def test_earliest_duplicate_and_overlap(self):
        rows=[receipt(1,T+10,T),receipt(2,T+20,T),receipt(3,T+3600),receipt(4,T+21600)]
        chosen,pending,overlap,dups=select(rows,T+50000)
        self.assertEqual([r["run_id"] for r in chosen],[1,4])
        self.assertEqual(overlap,[3]);self.assertEqual(dups,1)
        self.assertEqual(pending,[])
    def test_maturity_includes_next_open(self):
        a=receipt(1,T)
        self.assertEqual(select([a],T+14460)[1],[1])
        self.assertEqual(len(select([a],T+14760)[0]),1)
    def test_halt_persists_across_cohorts(self):
        def fetch(*args):raise HTTPError("https://example.com",429,"limited",{},None)
        c=BoundedFetch(fetch)
        with self.assertRaises(HTTPError):c("x")
        with self.assertRaises(OSError):c("y")
        self.assertEqual(c.calls,1);self.assertEqual(c.halted,429)
    def test_budget(self):
        c=BoundedFetch(lambda *args:{})
        for _ in range(MAX_CALLS):c("x")
        with self.assertRaises(OSError):c("x")
        self.assertEqual(c.calls,MAX_CALLS)
    def test_empty_summary(self):
        r=aggregate([])
        self.assertEqual(r["baseline"]["n"],0)
        self.assertIsNone(r["baseline"]["hit_rate_bounds"])
    def test_evaluate_only_mature(self):
        with patch("research.family_auto.wallet_grade",return_value={"outcomes":{}}) as g:
            r=evaluate([receipt(1,T),receipt(2,T+21600)],T+23000,fetch=lambda *args:{})
        self.assertEqual(r["graded_receipts"],1)
        self.assertEqual(r["pending_run_ids"],[2])
        self.assertEqual(g.call_count,1)
        self.assertFalse(r["promotion_allowed"])

if __name__=="__main__":unittest.main()
