import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.cross_oi_diagnostic import binance_contract,binance_history,agreement,BoundedClient,MAX_CALLS

T=36000
def row(t,q,a="LINK"):
    return {"symbol":a+"USDT","timestamp":t*1000,"sumOpenInterest":str(q),"sumOpenInterestValue":"10000"}
def meta():
    return {"symbols":[{"symbol":"LINKUSDT","baseAsset":"LINK","quoteAsset":"USDT","marginAsset":"USDT","contractType":"PERPETUAL","status":"TRADING"}]}
class CrossOI(unittest.TestCase):
    def test_metadata_identity(self):
        self.assertTrue(binance_contract(meta(),"LINK"))
        x=meta();x["symbols"][0]["marginAsset"]="USDC"
        self.assertFalse(binance_contract(x,"LINK"))
        x=meta();x["symbols"]*=2
        self.assertFalse(binance_contract(x,"LINK"))
    def test_exact_quantities(self):
        r=binance_history([row(T,120),row(T-3600,100),row(T-14400,80),row(T+300,1000)],"LINK",T)
        self.assertAlmostEqual(r["changes"]["1"],.2)
        self.assertAlmostEqual(r["changes"]["4"],.5)
        self.assertEqual(r["later_rows_excluded"],1)
    def test_missing_exact_endpoint(self):
        r=binance_history([row(T-300,100),row(T-3600,80)],"LINK",T)
        self.assertIsNone(r["changes"]["1"])
    def test_wrong_symbol_duplicates_bad_quantity(self):
        for rows in ([row(T,100,"UNI")],[row(T,100),row(T,100)],[row(T,0)]):
            with self.assertRaises(ValueError):binance_history(rows,"LINK",T)
    def test_agreement_missing_and_opposite(self):
        x={"changes":{"1":.02,"4":None}}
        y={"changes":{"1":-.01,"4":.05}}
        self.assertEqual(agreement(x,y)["1"]["status"],"opposite")
        self.assertEqual(agreement(x,y)["4"]["status"],"unknown")
        self.assertEqual(agreement(x,x)["1"]["status"],"both_increasing")
        self.assertEqual(agreement({"changes":{"1":0}},y)["1"]["status"],"flat_or_mixed")
    def test_restricted_venue_stops_only_that_venue(self):
        def req(v,p,args):
            if v=="binance":raise HTTPError("https://example.com",451,"restricted",{},None)
            return []
        c=BoundedClient(req,lambda:T+1)
        with patch("research.aligned_okx_history.time.sleep"):
            self.assertEqual(c.get("binance","/x",{},T)["status"],"http_error")
            self.assertEqual(c.get("binance","/x",{},T)["status"],"venue_halted")
            self.assertEqual(c.get("upbit","/x",{},T)["status"],"received")
        self.assertEqual(c.calls,2)
    def test_budget_and_api_rate_limit(self):
        c=BoundedClient(lambda *args:{"code":-1003},lambda:T+1)
        with patch("research.aligned_okx_history.time.sleep"):
            self.assertEqual(c.get("binance","/x",{},T)["status"],"api_error")
            self.assertEqual(c.get("binance","/x",{},T)["status"],"venue_halted")
            for _ in range(MAX_CALLS-1):
                c.get("upbit","/x",{},T)
            self.assertEqual(c.get("upbit","/x",{},T)["status"],"budget_exhausted")
        self.assertEqual(c.calls,MAX_CALLS)

if __name__=="__main__":unittest.main()
