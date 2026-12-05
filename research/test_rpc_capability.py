import unittest
from urllib.error import HTTPError
from research.rpc_capability import ProbeClient,probe,NETWORKS

T=1796461200
def block(n,t):
    return {"number":hex(n),"hash":"0x"+format(n,"064x"),"parentHash":"0x"+format(n-1,"064x"),"timestamp":hex(t)}
def client(responses):
    def request(q):
        v=responses.pop(0)
        if isinstance(v,Exception):raise v
        if isinstance(v,dict) and "error" in v:return dict(v,jsonrpc="2.0",id=q["id"])
        return {"jsonrpc":"2.0","id":q["id"],"result":v}
    return ProbeClient("https://example.invalid",request,lambda _:None)

class Capability(unittest.TestCase):
    def test_success_is_not_token_coverage(self):
        c=client(["0x2105",block(100,T),block(90,T-20),block(90,T-20),[]])
        r=probe("base",c,lambda:T)
        self.assertEqual(r["status"],"capability_observed")
        self.assertEqual(r["finalized_lag_seconds"],20)
        self.assertEqual(r["calls"],5)
        self.assertFalse(r["promotion_allowed"])
    def test_wrong_chain_stops(self):
        r=probe("base",client(["0x1"]),lambda:T)
        self.assertEqual(r["status"],"wrong_chain")
        self.assertEqual(r["calls"],1)
    def test_rate_limit_stops(self):
        r=probe("base",client(["0x2105",HTTPError("https://example.invalid",429,"limit",{},None)]),lambda:T)
        self.assertTrue(r["halted"])
        self.assertEqual(r["calls"],2)
        self.assertEqual(r["stages"]["latest"]["status"],"http_restricted")
    def test_missing_finalized_never_substitute_latest(self):
        r=probe("base",client(["0x2105",block(100,T),{"error":{"code":-32602}}]),lambda:T)
        self.assertEqual(r["status"],"unavailable")
        self.assertEqual(r["calls"],3)
        self.assertEqual(r["stages"]["finalized"]["code"],-32602)
    def test_anchor_changed(self):
        changed=block(90,T-20);changed["hash"]="0x"+"f"*64
        r=probe("base",client(["0x2105",block(100,T),block(90,T-20),changed]),lambda:T)
        self.assertEqual(r["status"],"anchor_mismatch")
        self.assertEqual(r["calls"],4)
    def test_invalid_finality_order(self):
        r=probe("base",client(["0x2105",block(100,T),block(101,T)]),lambda:T)
        self.assertEqual(r["status"],"invalid_anchor_order")
    def test_provider_restriction_rpc(self):
        r=probe("base",client(["0x2105",block(100,T),{"error":{"code":-32005}}]),lambda:T)
        self.assertTrue(r["halted"])
        self.assertEqual(r["stages"]["finalized"]["status"],"rpc_restricted")

if __name__=="__main__":unittest.main()
