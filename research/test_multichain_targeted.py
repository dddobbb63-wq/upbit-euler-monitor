import unittest
from unittest.mock import patch
from research.multichain_sample import Client, SOL_URL, SUI_URL, ORCA, SUI_TYPES
from research.multichain_targeted import (sol_index,sol_target,sui_object,sui_target,
    SOL_BUDGET,SUI_BUDGET,HAEDAL_COIN)
from research.test_multichain_sample import T,A,B,SIG,token,tx,sui_sample,change

def idx(sig=SIG,ts=T-5,err=None):
    return {"signature":sig,"slot":100,"blockTime":ts,"err":err,"confirmationStatus":"finalized"}
def detail():
    return dict(tx([token(A,10)],[token(B,10)]),slot=100,blockTime=T-5)
def rpc(calls):
    def request(b):
        value=calls.pop(0)
        return {"jsonrpc":"2.0","id":b["id"],**value}
    return request
def obj(addr="0x3",typ=HAEDAL_COIN):
    return {"address":addr,"asMoveObject":{"contents":{"type":{"repr":typ}}}}
def discovery(nodes):
    return {"data":{"objects":{"nodes":nodes,"pageInfo":{"hasNextPage":True}}}}

class Targeted(unittest.TestCase):
    def test_index_excludes_stale_failed_missing(self):
        selected,q=sol_index([idx(),idx("4"*88,T-901),idx("5"*88,T-5,{}),idx("6"*88,None)],T)
        self.assertEqual(len(selected),1)
        self.assertEqual(q,dict(failed=1,stale=1,missing_time=1))
    def test_index_duplicate_and_future(self):
        for rows in ([idx(),idx()],[idx(ts=T+1)]):
            with self.assertRaises(ValueError):sol_index(rows,T)
    def test_index_requires_finalized(self):
        row=idx();row["confirmationStatus"]="confirmed"
        with self.assertRaises(ValueError):sol_index([row],T)
    @patch("research.multichain_sample.time.sleep")
    def test_sol_match_and_budget(self,_):
        c=Client(SOL_URL,SOL_BUDGET,rpc([{"result":[idx()]},{"result":detail()}]))
        raw={};r=sol_target(c,raw,T)
        self.assertEqual(r["matched_transactions"],1)
        self.assertEqual(r["calls"],2)
        self.assertEqual(r["rows"][0]["owner_net_raw"],{A:"-10",B:"10"})
        self.assertEqual(sum(r["quality"].values()),r["index_rows"])
        self.assertFalse(r["promotion_allowed"])
    @patch("research.multichain_sample.time.sleep")
    def test_sol_conflicting_detail(self,_):
        d=detail();d["slot"]=101
        c=Client(SOL_URL,SOL_BUDGET,rpc([{"result":[idx()]},{"result":d}]))
        r=sol_target(c,{},T)
        self.assertEqual(r["quality"]["invalid_metadata"],1)
        self.assertEqual(r["status"],"no_valid_sample")
    @patch("research.multichain_sample.time.sleep")
    def test_sol_rate_limit_no_fanout(self,_):
        c=Client(SOL_URL,SOL_BUDGET,rpc([{"result":[idx(),idx("4"*88)]},
           {"error":{"code":-32429,"message":"Rate limit"}}]))
        r=sol_target(c,{},T)
        self.assertEqual(r["calls"],2)
        self.assertEqual(r["quality"]["unavailable"],1)
        self.assertEqual(r["quality"]["not_requested"],1)
    def test_sui_exact_object_and_duplicate(self):
        self.assertEqual(sui_object([obj("0x03"),obj("0x2")]),"0x2")
        for rows in ([obj(typ="0x2::coin::Coin<0x2::sui::SUI>")],[obj(),obj("0x03")]):
            with self.assertRaises(ValueError):sui_object(rows)
    @patch("research.multichain_sample.time.sleep")
    def test_sui_object_history(self,_):
        responses=[discovery([obj()]),{"data":sui_sample([change(SUI_TYPES["HAEDAL"],10)])["data"]}]
        requests=[]
        def req(b):requests.append(b);return responses.pop(0)
        c=Client(SUI_URL,SUI_BUDGET,req);r=sui_target(c,{},T)
        self.assertEqual(r["matched_transactions"],1)
        self.assertEqual(r["calls"],2)
        self.assertEqual(requests[1]["variables"],{"objectID":"0x3"})
        self.assertIsNone(r["exchange_netflow"])
    @patch("research.multichain_sample.time.sleep")
    def test_sui_empty_discovery_no_zero_inference(self,_):
        c=Client(SUI_URL,SUI_BUDGET,lambda b:discovery([]))
        r=sui_target(c,{},T)
        self.assertEqual(r["status"],"no_discovered_object")
        self.assertIsNone(r["matched_transactions"])
        self.assertEqual(r["calls"],1)
    @patch("research.multichain_sample.time.sleep")
    def test_sui_old_history_not_current(self,_):
        from research.test_multichain_sample import timestamp
        d=sui_sample([])["data"]
        d["transactions"]["nodes"][0]["effects"]["timestamp"]=timestamp(T-901)
        responses=[discovery([obj()]),{"data":d}]
        r=sui_target(Client(SUI_URL,SUI_BUDGET,lambda b:responses.pop(0)),{},T)
        self.assertEqual(r["status"],"no_recent_sample")
        self.assertIsNone(r["matched_transactions"])
    @patch("research.multichain_sample.time.sleep")
    def test_sui_truncated_no_valid(self,_):
        responses=[discovery([obj()]),{"data":sui_sample([],True)["data"]}]
        r=sui_target(Client(SUI_URL,SUI_BUDGET,lambda b:responses.pop(0)),{},T)
        self.assertEqual(r["status"],"no_valid_sample")
        self.assertEqual(r["quality"]["truncated"],1)
if __name__=="__main__":unittest.main()
