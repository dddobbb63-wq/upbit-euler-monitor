import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.marketwide_spot import batch,BATCH,SLOT,BudgetClient,MAX_CALLS,select as select_spot,chain_candidates
from research.expanded_chain import CONTRACTS,parse,derive,BLOCKS,CHUNK,query_plan,collect,ChainCollectionError,MAX_CALLS as CHAIN_MAX_CALLS
from research.marketwide_pilot import comparison,grade,FAMILIES
from research.marketwide_auto import trusted,select,aggregate,evaluate,BoundedFetch,WORKFLOW
from surge.cross_venue import Bar,STEP
from surge.onchain_erc20 import TOPIC
T=36000
def h(n):return "0x"+format(n,"064x")
def addr(a):return "0x"+"0"*24+a[2:]
def chain():
    hs=[{"number":n,"hash":h(n),"parent":h(n-1),"timestamp":T-900-(BLOCKS-n)*12} for n in range(1,BLOCKS+1)]
    return {"chain_id":1,"headers":hs,"anchor":hs[-1],"decimals":{a:18 for a in CONTRACTS},"calls":78,"received_at":T-60,
      "chunks":[{"lo":lo,"hi":hi,"addresses":addresses,"logs":[]} for lo,hi,addresses in query_plan(1,BLOCKS)]}
def row(signals,eligible=True):return {"eligible":eligible,"signals":dict(zip(FAMILIES,signals))}
def receipt(i,pub,cutoff=None):
    return {"run_id":i,"artifact_id":i,"publication":pub,"prediction":{"cutoff":int(pub//STEP)*STEP if cutoff is None else cutoff,"rows":{}}}
def bars():
    return {t:Bar(t,100.,106.,98.,102.,1.,100.) for t in range(T,T+14400,STEP)}
class MarketwidePilot(unittest.TestCase):
    def test_fifty_rotation(self):
        pool=[str(i) for i in range(128)]
        groups=[batch(pool,i*SLOT) for i in range(3)]
        self.assertEqual(set().union(*map(set,groups)),set(pool))
        self.assertTrue(all(len(set(g))==BATCH==50 for g in groups))
    def test_anchor_reservation_and_rotation(self):
        pool=sorted(["LINK","AAVE"]+["X"+str(i) for i in range(126)])
        ids={a:{"name":a,"networks":[]} for a in pool}
        ids["LINK"]["name"]="Chainlink"
        groups=[select_spot(pool,ids,i*SLOT) for i in range(3)]
        self.assertEqual(chain_candidates(pool,ids),["AAVE","LINK"])
        self.assertTrue(all(len(set(g))==50 and g[:2]==["AAVE","LINK"] for g in groups))
        self.assertEqual(set().union(*map(set,groups)),set(pool))
    def test_anchor_contract_conflict(self):
        ids={"LINK":{"name":"Chainlink","networks":[{"id":"ethereum","contract_address":"0x"+"1"*40}]},
             "BAT":{"name":"Different project","networks":[]}}
        self.assertEqual(chain_candidates(["BAT","LINK"],ids),[])
        ids["LINK"]["networks"][0]["contract_address"]=CONTRACTS["LINK"]
        self.assertEqual(chain_candidates(["BAT","LINK"],ids),["LINK"])
    def test_anchor_missing_metadata_is_provisional(self):
        ids={"LINK":{"name":"Chainlink","networks":[]}}
        self.assertEqual(select_spot(["LINK"],ids,T),["LINK"])
        self.assertEqual(select_spot([],{},T),[])
    def test_spot_budget(self):
        c=BudgetClient(lambda *a:[],lambda:T)
        with patch("research.marketwide_spot.time.sleep"):
            for _ in range(MAX_CALLS):c.get("upbit","/x",{},T)
        self.assertEqual(c.calls,151)
        self.assertEqual(c.get("upbit","/x",{},T)["status"],"budget_exhausted")
    def test_chain_scope_and_zero(self):
        r=derive(chain(),T,T+20)
        self.assertEqual(len(CONTRACTS),11)
        self.assertEqual(len(set(CONTRACTS.values())),11)
        self.assertTrue(all(len(a)==42 for a in CONTRACTS.values()))
        self.assertEqual(len(r["rows"]),11)
        self.assertFalse(r["rows"]["BAT"]["boundary_observed"])
    def test_chain_future_or_unavailable(self):
        self.assertEqual(derive(chain(),T-1000,T+20)["status"],"unaligned")
        self.assertEqual(derive(None,T,T+20)["status"],"unavailable")
    def test_chain_corrupt(self):
        s=chain();s["headers"][2]["parent"]=h(999)
        with self.assertRaises(ValueError):derive(s,T,T+20)
        s=chain();s["chunks"].pop()
        with self.assertRaises(ValueError):derive(s,T,T+20)
    def test_parse_and_duplicate_log(self):
        s=chain();a="0x"+"1"*40;b="0x"+"2"*40
        r={"address":CONTRACTS["BAT"],"blockNumber":"0x1","blockHash":h(1),"removed":False,
           "topics":[TOPIC,addr(a),addr(b)],"data":h(5),"transactionHash":h(100),"logIndex":"0x0"}
        chunk=next(c for c in s["chunks"] if c["lo"]==1 and CONTRACTS["BAT"] in c["addresses"])
        chunk["logs"]=[r]
        self.assertEqual(derive(s,T,T+20)["rows"]["BAT"]["events"],1)
        chunk["logs"].append(r)
        with self.assertRaises(ValueError):derive(s,T,T+20)
    def test_query_plan_complete_and_bounded(self):
        plan=query_plan(1,BLOCKS)
        self.assertTrue(all(1<=len(a)<=3 for _,_,a in plan))
        for lo in range(1,BLOCKS+1,CHUNK):
            self.assertEqual([x for l,_,a in plan if l==lo for x in a],list(CONTRACTS.values()))
        self.assertLessEqual(3+len(CONTRACTS)+BLOCKS+len(plan),CHAIN_MAX_CALLS)
    def test_wrong_group_is_not_valid_log(self):
        s=chain()
        s["chunks"][0]["addresses"]=s["chunks"][1]["addresses"]
        with self.assertRaises(ValueError):derive(s,T,T+20)
    def test_restriction_preserves_stage_and_does_not_retry(self):
        class Restricted:
            calls=0
            halted_status=None
            def call(self,*args):
                self.calls+=1
                self.halted_status=429
                raise HTTPError("https://example.com",429,"limit",{},None)
        c=Restricted()
        with self.assertRaises(ChainCollectionError) as caught:collect(c)
        self.assertEqual(c.calls,1)
        self.assertEqual(caught.exception.details,{"stage":"chain_id","calls":1,"error":"HTTPError","http_status":429,"halted_status":429})
    def test_common_support_and_unknown(self):
        p={"rows":{"LINK":row((True,True,True)),"AAVE":row((False,None,False)),"COMP":row((True,True,True),False)}}
        with patch("research.marketwide_pilot.time.sleep"):
            r=grade(p,T-1,T+14460,fetch=lambda v,m,*a:bars() if m=="KRW-LINK" else {})
        c=r["comparison"];self.assertEqual(c["baseline"]["14400"]["hit_rate_bounds"],[.5,1.])
        self.assertEqual(c["all_present"]["14400"]["n"],1)
        self.assertEqual(c["families"]["okx"]["missing"]["14400"]["unknown"],1)
        self.assertEqual(r["calls"],2)
    def test_no_early_grade(self):
        with self.assertRaises(ValueError):grade({"rows":{}},T,T+14460,fetch=lambda *a:self.fail("early"))
    def test_receipt_selection(self):
        rows=[receipt(1,T+10,T),receipt(2,T+20,T),receipt(3,T+3600),receipt(4,T+21600),receipt(5,T+43200)]
        chosen,pending,overlap,dups=select(rows,T+45000)
        self.assertEqual([r["run_id"] for r in chosen],[1,4])
        self.assertEqual(pending,[5]);self.assertEqual(overlap,[3]);self.assertEqual(dups,1)
    def test_provenance(self):
        r={"id":1,"conclusion":"success","event":"schedule","run_attempt":1,"head_branch":"main",
           "repository":{"id":2},"head_repository":{"id":2},"path":WORKFLOW+"@main"}
        self.assertTrue(trusted(r,2,"main",3))
        self.assertFalse(trusted(dict(r,event="pull_request"),2,"main",3))
        self.assertFalse(trusted(dict(r,run_attempt=2),2,"main",3))
    def test_batch_halt(self):
        def req(*a):raise HTTPError("https://example.com",429,"limit",{},None)
        c=BoundedFetch(req)
        with self.assertRaises(HTTPError):c("a")
        with self.assertRaises(OSError):c("b")
        self.assertEqual(c.calls,1)
    def test_aggregate_empty(self):
        self.assertIsNone(aggregate([])["baseline"]["14400"]["hit_rate_bounds"])
    def test_evaluate_mature_only(self):
        r=evaluate([receipt(1,T),receipt(2,T+21600)],T+23000,fetch=lambda *a:self.fail("no eligible"))
        self.assertEqual(r["graded_receipts"],1)
        self.assertEqual(r["pending"],[2])
        self.assertFalse(r["promotion_allowed"])
if __name__=="__main__":unittest.main()
