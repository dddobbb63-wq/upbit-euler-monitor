import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.adaptive_coverage import BudgetClient,batch,coverage,plan,derive,BATCH,MAX_CALLS,SLOT
from research.identity_spot import CURRENCY
from research.test_universe_discovery import snapshot,T
from surge.cross_venue import Bar,STEP

def bars(t=T,hours=2):
    return {i:Bar(i,100.,102.,99.,101.,5.,500.) for i in range(t-hours*3600,t,STEP)}

class AdaptiveCoverage(unittest.TestCase):
    def test_batch_rotation(self):
        pool=[str(i) for i in range(128)]
        groups=[batch(pool,i*SLOT) for i in range(5)]
        self.assertEqual(set().union(*map(set,groups)),set(pool))
        self.assertTrue(all(len(set(g))==BATCH for g in groups))
        self.assertEqual(batch([],T),[])
    def test_complete(self):
        a=bars();r=coverage(a,a,T)
        self.assertEqual(r["status"],"complete")
        self.assertEqual(r["matched_5m"],24)
        self.assertEqual(r["fully_matched_15m_groups"],8)
        self.assertAlmostEqual(r["strict_returns"]["upbit"],.01)
    def test_sparse_internal_not_imputed(self):
        a=bars();b=bars();del a[T-600];del b[T-900]
        r=coverage(a,b,T)
        self.assertEqual(r["status"],"endpoint_only")
        self.assertIsNone(r["strict_returns"])
        self.assertEqual(r["matched_5m"],22)
        self.assertEqual(r["observed_nonempty_15m_groups"],8)
        self.assertEqual(r["fully_matched_15m_groups"],7)
        self.assertEqual(r["upbit_missing"],[T-600])
    def test_boundary_missing(self):
        a=bars();b=bars();del a[T-STEP]
        r=coverage(a,b,T)
        self.assertEqual(r["status"],"boundary_missing")
        self.assertIsNone(r["endpoint_only_returns"])
    def test_empty_group(self):
        a=bars()
        for i in (T-900,T-600,T-300):del a[i]
        self.assertEqual(coverage(a,bars(),T)["observed_nonempty_15m_groups"],7)
    def test_budget_and_deadline(self):
        c=BudgetClient(lambda *a:[],lambda:T+1)
        with patch("research.adaptive_coverage.time.sleep"):
            for _ in range(MAX_CALLS):self.assertEqual(c.get("upbit","/x",{},T)["status"],"received")
        self.assertEqual(c.get("upbit","/x",{},T)["status"],"budget_exhausted")
        c=BudgetClient(lambda *a:self.fail("late request"),lambda:T+556)
        self.assertEqual(c.get("upbit","/x",{},T)["status"],"deadline")
    def test_halt_inherits_and_persists(self):
        def req(*a):raise HTTPError("https://example.com",429,"limited",{},None)
        c=BudgetClient(req,lambda:T+1,{"coinbase":451})
        with patch("research.adaptive_coverage.time.sleep"):
            self.assertEqual(c.get("coinbase","/x",{},T)["status"],"venue_halted")
            self.assertEqual(c.get("upbit","/x",{},T)["status"],"http_error")
            self.assertEqual(c.get("upbit","/x",{},T)["status"],"venue_halted")
        self.assertEqual(c.calls,1)
    def test_okx_plan_requires_candidate(self):
        inv={"rows":{"LINK":{"venues":{"okx":"ticker_contract_candidate"}}}}
        self.assertEqual(plan("LINK",T,inv)["okx"][2]["instId"],"LINK-USDT-SWAP")
        inv["rows"]["LINK"]["venues"]["okx"]="unavailable"
        self.assertNotIn("okx",plan("LINK",T,inv))
    def test_invalid_cohort(self):
        inv=snapshot()
        meta={**dict(zip(("venue","path","params"),CURRENCY)),"status":"received","received_at":T+10,
              "raw":[{"id":"LINK","name":"Chainlink"},{"id":"NEW","name":"Other"}]}
        s={"inventory":inv,"currency":meta,"selected":[],"rows":{},"calls":1,"halted":{}}
        with self.assertRaises(ValueError):derive(s,T+20)

if __name__=="__main__":unittest.main()
