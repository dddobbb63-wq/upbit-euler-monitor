import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.universe_discovery import REQUESTS,MAX_CALLS,derive,capture,market_state
from research.aligned_okx_history import Client

T=36000
def domestic(a,n,warning=False):
    return {"market":"KRW-"+a,"english_name":n,"market_event":{"warning":warning,"caution":{}}}
def cb(a):
    return {"id":a+"-USD","status":"online","trading_disabled":False,"base_currency":a,"quote_currency":"USD"}
def bn(a):
    return {"symbol":a+"USDT","status":"TRADING","isSpotTradingAllowed":True,"baseAsset":a,"quoteAsset":"USDT"}
def ok(a):
    return {"instId":a+"-USDT-SWAP","instType":"SWAP","settleCcy":"USDT","ctType":"linear","state":"live","uly":a+"-USDT"}
def snapshot():
    raw={"upbit":[domestic("LINK","Chainlink"),domestic("NEW","New Project"),domestic("UNI","Uniswap",True),domestic("USDT","Tether")],
         "bithumb":[domestic("LINK"," chainlink "),domestic("NEW","Different")],
         "coinbase":[cb("LINK"),cb("NEW"),cb("UNI")],
         "binance":{"symbols":[bn("LINK"),bn("NEW")]},
         "okx":{"code":"0","data":[ok("LINK"),ok("NEW")]}}
    return {"cutoff":T,"calls":MAX_CALLS,"halted":{},"requests":{v:{**dict(zip(("venue","path","params"),req)),
           "raw":raw[v],"status":"received","received_at":T+10} for v,req in REQUESTS.items()}}

class UniverseDiscovery(unittest.TestCase):
    def test_full_inventory_and_fixed_review_priority(self):
        r=derive(snapshot(),T+20)
        self.assertEqual(r["counts"]["krw_markets"],4)
        self.assertEqual(r["counts"]["domestic_inventory_ready"],2)
        self.assertEqual(r["identity_review_queue"],["LINK","NEW"])
        self.assertTrue(r["rows"]["LINK"]["ethereum_registry_candidate"])
        self.assertFalse(r["rows"]["NEW"]["reviewed_project_name"])
        self.assertEqual(r["rows"]["NEW"]["venues"]["bithumb"],"name_unconfirmed")
        self.assertTrue(all(not x["cross_venue_identity_verified"] for x in r["rows"].values()))
        self.assertFalse(r["promotion_allowed"])
    def test_caution_and_stable_never_queued(self):
        r=derive(snapshot(),T+20)
        self.assertEqual(r["rows"]["UNI"]["domestic_status"],"caution")
        self.assertEqual(r["rows"]["USDT"]["domestic_status"],"excluded_reference_or_peg")
        self.assertNotIn("UNI",r["identity_review_queue"])
    def test_missing_venue_not_no_listing(self):
        s=snapshot();s["requests"]["coinbase"]["status"]="http_error"
        r=derive(s,T+20)
        self.assertEqual(r["rows"]["LINK"]["venues"]["coinbase"],"unavailable")
        self.assertEqual(r["counts"]["venue_states"]["coinbase"],{"unavailable":2})
    def test_duplicate_venue_rejected(self):
        s=snapshot();s["requests"]["okx"]["raw"]["data"].append(ok("LINK"))
        r=derive(s,T+20)
        self.assertEqual(r["rows"]["LINK"]["venues"]["okx"],"unavailable")
    def test_wrong_contract_and_pair(self):
        s=snapshot();s["requests"]["okx"]["raw"]["data"][0]["ctType"]="inverse"
        s["requests"]["coinbase"]["raw"][0]["base_currency"]="OTHER"
        r=derive(s,T+20)
        self.assertEqual(r["rows"]["LINK"]["venues"]["okx"],"contract_unconfirmed")
        self.assertEqual(r["rows"]["LINK"]["venues"]["coinbase"],"pair_mismatch")
    def test_missing_domestic_and_budget(self):
        s=snapshot();s["requests"]["upbit"]["status"]="unavailable"
        with self.assertRaises(ValueError):derive(s,T+20)
        s=snapshot();s["calls"]=MAX_CALLS+1
        with self.assertRaises(ValueError):derive(s,T+20)
    def test_future_receipt_and_stale(self):
        s=snapshot();s["requests"]["coinbase"]["received_at"]=T+21
        self.assertEqual(derive(s,T+20)["rows"]["LINK"]["venues"]["coinbase"],"unavailable")
        self.assertEqual(derive(snapshot(),T+601)["status"],"stale")
    def test_five_calls_no_retry_after_restriction(self):
        calls=[]
        def request(v,p,args):
            calls.append(v)
            if v=="binance":raise HTTPError("https://example.com",451,"restricted",{},None)
            return snapshot()["requests"][v]["raw"]
        with patch("research.aligned_okx_history.time.sleep"):
            s=capture(Client(request,lambda:T+10),T)
        self.assertEqual(len(calls),MAX_CALLS)
        self.assertEqual(s["halted"],{"binance":451})
        self.assertEqual(derive(s,T+20)["rows"]["LINK"]["venues"]["binance"],"unavailable")

if __name__=="__main__":unittest.main()
