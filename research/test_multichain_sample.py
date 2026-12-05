import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.multichain_sample import (
    Client,ORCA,SUI_TYPES,sol_changes,sol_derive,sui_derive,coin_type,unsigned,signed,SOL_MAX)
from datetime import datetime,timezone

T=1796433900
A="1"*32
B="2"*32
SIG="3"*88
def timestamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()
def token(owner,q,index=0,mint=ORCA):
    return {"owner":owner,"accountIndex":index,"mint":mint,
            "uiTokenAmount":{"amount":str(q),"decimals":6}}
def tx(pre,post):
    return {"transaction":{"signatures":[SIG]},"meta":{"err":None,"preTokenBalances":pre,"postTokenBalances":post}}
def sol_sample(t):
    return {"finalized_slot":132,"slots":[100],"received_at":T,"calls":3,
            "blocks":[{"slot":100,"block":{"blockTime":T-5,"blockhash":A,"transactions":[t]}}]}
def sui_sample(nodes,more=False):
    return {"received_at":T,"calls":1,"data":{"checkpoint":{"sequenceNumber":100,"timestamp":timestamp(T-1),"digest":"checkpoint"},
        "transactions":{"pageInfo":{"hasPreviousPage":True},"nodes":[{"digest":"digest","effects":{"status":"SUCCESS",
            "timestamp":timestamp(T-2),"checkpoint":{"sequenceNumber":99},
            "balanceChanges":{"pageInfo":{"hasNextPage":more},"nodes":nodes}}}]}}}
def change(coin,amount,owner="0x1"):
    return {"coinType":{"repr":coin},"owner":{"address":owner},"amount":str(amount)}
class MultichainSample(unittest.TestCase):
    def test_owner_level_transfer(self):
        t=tx([token(A,10),token(B,0,1)],[token(A,4),token(B,6,1)])
        self.assertEqual(sol_changes(t),{A:-6,B:6})
    def test_version_one_balance_schema(self):
        t=tx([token(A,10)],[token(B,10)])
        t["version"]=1
        self.assertEqual(sol_changes(t),{A:-10,B:10})
        t["version"]=2
        with self.assertRaises(ValueError):sol_changes(t)
    def test_internal_owner_net_zero(self):
        t=tx([token(A,10)],[token(A,0),token(A,10,1)])
        self.assertEqual(sol_changes(t),{})
    def test_other_mint_not_joined(self):
        self.assertEqual(sol_changes(tx([token(A,10,mint="Other")],[])),{})
    def test_missing_is_not_zero(self):
        t=tx(None,[])
        self.assertIsNone(sol_changes(t))
        r=sol_derive(sol_sample(t),T)
        self.assertEqual(r["missing_or_failed_metadata"],1)
        self.assertIsNone(r["exchange_netflow"])
    def test_sol_signature_and_time(self):
        s=sol_sample(tx([token(A,10)],[token(B,10)]))
        self.assertEqual(sol_derive(s,T)["matched_transactions"],1)
        s["blocks"][0]["block"]["transactions"]*=2
        with self.assertRaises(ValueError):sol_derive(s,T)
    def test_duplicate_account(self):
        with self.assertRaises(ValueError):sol_changes(tx([token(A,1),token(B,1)],[]))
    def test_sui_canonical_type(self):
        self.assertEqual(coin_type("0x0002::sui::SUI"),SUI_TYPES["SUI"])
        self.assertIsNone(coin_type("not-a-coin"))
        self.assertNotEqual(coin_type("0x3::sui::SUI"),SUI_TYPES["SUI"])
    def test_sui_owner_changes(self):
        s=sui_sample([change(SUI_TYPES["HAEDAL"],10),change(SUI_TYPES["HAEDAL"],-10,"0x2"),
                      change("0x0002::sui::SUI",-4)])
        r=sui_derive(s,T)
        self.assertEqual(r["matched_transactions"],{"SUI":1,"HAEDAL":1})
        self.assertEqual(r["rows"]["HAEDAL"][0]["owner_net_raw"],{"0x1":"10","0x2":"-10"})
        self.assertIsNone(r["exchange_netflow"])
    def test_sui_truncated_page(self):
        r=sui_derive(sui_sample([change(SUI_TYPES["HAEDAL"],10)],True),T)
        self.assertEqual(r["missing_truncated_or_failed"],1)
        self.assertEqual(r["matched_transactions"]["HAEDAL"],0)
    def test_future_checkpoint(self):
        s=sui_sample([]);s["data"]["transactions"]["nodes"][0]["effects"]["checkpoint"]["sequenceNumber"]=101
        with self.assertRaises(ValueError):sui_derive(s,T)
    def test_amount_bounds(self):
        for x in ("1.0","01","-1","NaN",str(2**128)):
            with self.assertRaises(ValueError):unsigned(x)
        for x in ("-0","1e3",str(2**127)):
            with self.assertRaises(ValueError):signed(x)
    def test_rpc_error_preserves_method_and_code(self):
        c=Client("https://example.com",SOL_MAX,lambda b:{"jsonrpc":"2.0","id":b["id"],"error":{"code":-32004,"message":"Block not available"}})
        with patch("research.multichain_sample.time.sleep"):
            with self.assertRaisesRegex(ValueError,"getBlock code=-32004"):
                c.rpc("getBlock",[])
        self.assertEqual(c.calls,1)
    def test_slot_sample_excludes_fresh_edge(self):
        s=sol_sample(tx([],[]));s["finalized_slot"]=100
        with self.assertRaises(ValueError):sol_derive(s,T)
    def test_rpc_rate_limit_stops(self):
        c=Client("https://example.com",SOL_MAX,lambda b:{"jsonrpc":"2.0","id":b["id"],"error":{"code":-32429,"message":"Too many requests"}})
        with patch("research.multichain_sample.time.sleep"):
            with self.assertRaises(ValueError):c.rpc("getBlock",[])
            with self.assertRaises(RuntimeError):c.rpc("getBlock",[])
        self.assertEqual(c.calls,1)
    def test_halt_no_retry(self):
        def req(body):raise HTTPError("https://example.com",429,"restricted",{},None)
        c=Client("https://example.com",SOL_MAX,req)
        with patch("research.multichain_sample.time.sleep"):
            with self.assertRaises(HTTPError):c.call({})
            with self.assertRaises(RuntimeError):c.call({})
        self.assertEqual(c.calls,1)

    def test_sol_quality_partitions_sample(self):
        import copy
        cases=[tx([token(A,10)],[token(B,10)]),tx([],[]),tx(None,[]),tx([],[]),tx([token(A,1),token(A,2)],[]),tx([],[])]
        cases[3]["meta"]["err"]={"InstructionError":[0,"Custom"]}
        del cases[5]["meta"]["err"]
        sample=sol_sample(cases[0])
        for i,t in enumerate(cases):
            t["transaction"]["signatures"]=[str(i+2)*88]
        sample["blocks"][0]["block"]["transactions"]=cases
        r=sol_derive(sample,T)
        self.assertEqual(r["quality"],dict(failed=1,missing_metadata=2,invalid_metadata=1,complete=2))
        self.assertEqual(r["complete_without_match"],1)
        self.assertAlmostEqual(r["complete_sample_fraction"],2/6)
        self.assertEqual(sum(r["quality"].values()),r["transactions"])
    def test_sui_quality_partitions_sample(self):
        import copy
        s=sui_sample([change(SUI_TYPES["HAEDAL"],10)])
        good=s["data"]["transactions"]["nodes"][0]
        nodes=[copy.deepcopy(good) for _ in range(5)]
        for i,t in enumerate(nodes):t["digest"]=str(i)
        nodes[1]["effects"]["status"]="FAILURE"
        nodes[2]["effects"]["balanceChanges"]["pageInfo"]["hasNextPage"]=True
        nodes[3]["effects"]["balanceChanges"]["nodes"][0]["amount"]="invalid"
        del nodes[4]["effects"]["balanceChanges"]["pageInfo"]["hasNextPage"]
        s["data"]["transactions"]["nodes"]=nodes
        r=sui_derive(s,T)
        self.assertEqual(r["quality"],dict(failed=1,missing_metadata=1,truncated=1,invalid_metadata=1,complete=1))
        self.assertEqual(r["complete_without_match"],{"SUI":1,"HAEDAL":0})
        self.assertEqual(sum(r["quality"].values()),r["sampled_transactions"])
    def test_sui_no_complete_sample_is_not_no_activity(self):
        r=sui_derive(sui_sample([],True),T)
        self.assertEqual(r["complete_sample_fraction"],0)
        self.assertIsNone(r["complete_window"])
        self.assertIsNone(r["exchange_netflow"])
        self.assertFalse(r["promotion_allowed"])
    def test_sol_empty_block_no_fraction(self):
        s=sol_sample(tx([],[]))
        s["blocks"][0]["block"]["transactions"]=[]
        r=sol_derive(s,T)
        self.assertIsNone(r["complete_sample_fraction"])
        self.assertEqual(r["complete_without_match"],0)
    def test_sol_boolean_version_rejected(self):
        t=tx([],[]);t["version"]=True
        with self.assertRaises(ValueError):sol_changes(t)
    def test_sui_malformed_page_distinct_from_truncation(self):
        s=sui_sample([])
        s["data"]["transactions"]["nodes"][0]["effects"]["balanceChanges"]["pageInfo"]["hasNextPage"]=0
        r=sui_derive(s,T)
        self.assertEqual(r["quality"]["missing_metadata"],1)
        self.assertEqual(r["quality"]["truncated"],0)

if __name__=="__main__":unittest.main()
