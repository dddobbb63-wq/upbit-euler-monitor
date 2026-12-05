import unittest
from research.test_full_universe_monitor import fixture
from research.test_universe_discovery import T
from research.full_universe_monitor import derive
from research.universe_chain import registry,ethereum_plan,address,collect_eth
from research.universe_research import sparse,predict,grade,metrics
from research.universe_research_grade import select,trusted
from surge.cross_venue import Bar,STEP
from surge.evaluation_core import next_open

class UniversePipeline(unittest.TestCase):
    def test_sparse_without_imputation(self):
        b={k:Bar(k,100,103,99,102,10 if k<T-3*STEP else 30,1000) for k in range(T-24*STEP,T,STEP)}
        del b[T-2*STEP]
        for k in list(b)[:10]:del b[k]
        r=sparse(b,T)
        self.assertEqual(r["recent_observed"],2)
        self.assertAlmostEqual(r["return_15m"],.02)
        self.assertEqual(r["relative_observed_volume"],3)
        del b[T-STEP]
        self.assertIsNone(sparse(b,T)["return_15m"])
    def test_registry_new_and_unknown(self):
        r=registry(derive(fixture(),T+30)["rows"])
        self.assertEqual(len(r),4)
        self.assertEqual(r["LINK"]["candidates"][0]["source"],"reviewed_registry")
        self.assertFalse(r["LINK"]["identity_verified"])
        self.assertEqual(r["USDT"]["candidates"],[])
        self.assertEqual({a for a,x in ethereum_plan(r,T)},{"LINK","UNI"})
    def test_shared_contract_conflict(self):
        rows=derive(fixture(),T+30)["rows"]
        x=rows["LINK"]["chain"]["registry_contract"]
        rows["NEW"]["chain"]["reported_networks"]=[{"network":"ethereum","contract_address":x}]
        r=registry(rows)
        self.assertEqual(r["LINK"]["candidates"][0]["status"],"shared_address_conflict")
        self.assertEqual({a for a,x in ethereum_plan(r,T)},{"UNI"})
    def test_address_strict(self):
        self.assertIsNone(address("ethereum","0x"+"0"*40))
        self.assertIsNone(address("solana","invalid"))
        self.assertEqual(address("sui","0x0002::sui::SUI"),"0x2::sui::SUI")
    def test_wrong_chain_fails_closed(self):
        class C:
            calls=0
            halted_status=None
            def call(self,*args):
                self.calls+=1;return "0x2"
        raw,r=collect_eth(registry(derive(fixture(),T+30)["rows"]),T,C(),lambda:T+20)
        self.assertEqual(r["status"],"unavailable")
        self.assertEqual(r["calls"],1)
    def test_prediction_keeps_all_and_missing(self):
        p=predict(fixture(),{"rows":{}},T+30)
        self.assertEqual(p["markets"],4)
        self.assertIsNone(p["rows"]["NEW"]["signals"]["wallet"])
        self.assertFalse(p["rows"]["UNI"]["eligible"])
        self.assertFalse(p["promotion_allowed"])
    def test_grade_no_future_or_unknown_as_loss(self):
        p=predict(fixture(),{"rows":{}},T+30)
        with self.assertRaises(ValueError):grade(p,T+31,T+32,lambda *a:{},lambda x:None)
        g=grade(p,T+31,T+20000,lambda *a:{},lambda x:None)
        self.assertEqual(g["calls"],p["eligible"])
        self.assertEqual(g["metrics"]["900"]["all"]["unknown"],p["eligible"])
        self.assertEqual(g["entry"],next_open(T+31,STEP))
    def test_receipt_selection_earliest_slot(self):
        now=100000;slot=int((now-14400-600)//21600)-1
        a={"pub":slot*21600+100,"artifact_id":1}
        b={"pub":slot*21600+200,"artifact_id":2}
        self.assertEqual(select([b,a],now),a)
        self.assertIsNone(select([],now))
    def test_pr_receipt_not_trusted(self):
        r={"conclusion":"success","event":"pull_request","run_attempt":1,"head_branch":"main","repository":{"id":1},"head_repository":{"id":1},"path":".github/workflows/universe-research.yml"}
        self.assertFalse(trusted(r,1,"main"))
if __name__=="__main__":unittest.main()
