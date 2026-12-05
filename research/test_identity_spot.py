import unittest
from research.identity_spot import identity,currencies,batch,plan,derive,CURRENCY,MAX_CALLS
from research.test_universe_discovery import snapshot,T
from research.wallet_coverage import TOKEN_SCOPE

def row(n="Chainlink",state="ticker_pair_candidate"):
    return {"name":n,"venues":{"coinbase":state}}

class IdentitySpot(unittest.TestCase):
    def test_exact_name_and_reviewed_alias(self):
        self.assertEqual(identity(row(),"LINK",{"LINK":{"name":" chainlink "}})["status"],"name_match_candidate")
        self.assertEqual(identity(row("Lido DAO"),"LDO",{"LDO":{"name":"Lido DAO Token"}})["status"],"name_match_candidate")
    def test_ticker_only_not_selected(self):
        self.assertEqual(identity(row(),"LINK",{"LINK":{"name":"Other"}})["status"],"name_unconfirmed")
        self.assertEqual(identity(row(),"LINK",None)["status"],"currency_metadata_unavailable")
        self.assertEqual(identity(row(),"LINK",{})["status"],"currency_missing")
    def test_contract_conflict(self):
        m={"LINK":{"name":"Chainlink","supported_networks":[{"id":"ethereum","contract_address":"0x"+"1"*40}]}}
        self.assertEqual(identity(row(),"LINK",m)["status"],"ethereum_registry_conflict")
        m["LINK"]["supported_networks"][0]["contract_address"]=TOKEN_SCOPE["LINK"]
        r=identity(row(),"LINK",m)
        self.assertTrue(r["ethereum_registry_match"])
        self.assertFalse(r["cross_venue_identity_verified"])
    def test_missing_network_not_conflict(self):
        self.assertIsNone(identity(row(),"LINK",{"LINK":{"name":"Chainlink"}})["ethereum_registry_match"])
    def test_duplicate_currency(self):
        with self.assertRaises(ValueError):currencies([{"id":"LINK"},{"id":"LINK"}])
    def test_rotation_covers_stable_pool(self):
        pool=[str(i) for i in range(23)]
        groups=[batch(pool,i*21600) for i in range(3)]
        self.assertEqual(set().union(*map(set,groups)),set(pool))
        self.assertTrue(all(len(set(g))==10 for g in groups))
        self.assertEqual(batch([],T),[])
    def test_exact_plan(self):
        r=plan("LINK",T)
        self.assertEqual(r["upbit"][2]["market"],"KRW-LINK")
        self.assertEqual(r["coinbase"][1],"/products/LINK-USD/candles")
    def test_derive_missing_pair_is_unknown(self):
        inv=snapshot()
        meta={**dict(zip(("venue","path","params"),CURRENCY)),"status":"received","received_at":T+10,
              "raw":[{"id":"LINK","name":"Chainlink"},{"id":"NEW","name":"Other"}]}
        rows={"LINK":{v:{**dict(zip(("venue","path","params"),req)),"status":"unavailable"} for v,req in plan("LINK",T).items()}}
        s={"inventory":inv,"currency":meta,"selected":["LINK"],"rows":rows,"calls":3,"halted":{}}
        r=derive(s,T+20)
        self.assertEqual(r["name_match_pool"],1)
        self.assertEqual(r["matched_ready"],[])
        self.assertFalse(r["promotion_allowed"])
        s["selected"]=["NEW"]
        with self.assertRaises(ValueError):derive(s,T+20)
        s["selected"]=["LINK"];s["calls"]=MAX_CALLS+1
        with self.assertRaises(ValueError):derive(s,T+20)
if __name__=="__main__":unittest.main()
