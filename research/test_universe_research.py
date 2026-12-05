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
        self.assertEqual(g["calls"],p["markets"])
        self.assertEqual(g["metrics"]["900"]["whole_universe"]["unknown"],p["markets"])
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

    def test_dynamic_solana_mint_and_sui_type(self):
        from research.multichain_sample import sol_changes,sui_derive
        from research.test_multichain_sample import token,tx,A,B,sui_sample,change
        from research.test_multichain_sample import T as CT
        mint="2"*32
        t=tx([token(A,10,mint=mint)],[token(B,10,mint=mint)])
        self.assertEqual(sol_changes(t,mint),{A:-10,B:10})
        self.assertEqual(sol_changes(t),{})
        coin="0x3::example::COIN"
        r=sui_derive(sui_sample([change(coin,15)]),CT,{"TEST":coin})
        self.assertEqual(r["matched_transactions"],{"TEST":1})
        self.assertFalse(r["promotion_allowed"])
    def test_dynamic_network_plan(self):
        from research.universe_chain import sampled_plan
        rows=derive(fixture(),T+30)["rows"]
        rows["NEW"]["chain"]["reported_networks"]=[{"network":"solana","contract_address":"2"*32},{"network":"sui","contract_address":"0x3::example::COIN"}]
        ledger=registry(rows)
        self.assertEqual(sampled_plan(ledger,"solana"),{"NEW":"2"*32})
        self.assertEqual(sampled_plan(ledger,"sui"),{"NEW":"0x3::example::COIN"})


    def test_catalog_exact_unique_not_ticker_only(self):
        from research.universe_catalog import match
        rows={"NEW":{"name":"New Project"},"OTHER":{"name":"Wrong Name"}}
        x="0x"+"1"*40
        raw=[{"id":"new","symbol":"new","name":"New Project","platforms":{"base":x}},
             {"id":"other","symbol":"other","name":"Other Name","platforms":{"ethereum":x}}]
        r,status=match(rows,raw)
        self.assertEqual(r,{"NEW":[("base",x)]})
        self.assertEqual(status["per_asset"]["OTHER"],"no_exact_match")
        raw.append(dict(raw[0],id="duplicate-name"))
        r,status=match(rows,raw)
        self.assertEqual(r,{})
        self.assertEqual(status["per_asset"]["NEW"],"ambiguous")
    def test_extra_network_plan_and_conflicts(self):
        rows=derive(fixture(),T+30)["rows"]
        x="0x"+"1"*40
        r=registry(rows,{"NEW":[("base",x)]})
        self.assertEqual(ethereum_plan(r,T,"base"),[("NEW",x)])
        self.assertEqual(r["NEW"]["candidates"][0]["source"],"catalog_name_symbol_candidate")
        self.assertFalse(r["NEW"]["identity_verified"])
        r=registry(rows,{"NEW":[("base",x)],"LINK":[("base",x)]})
        self.assertEqual(ethereum_plan(r,T,"base"),[])
    def test_extra_chain_id_mismatch_and_no_cross_chain_labels(self):
        class C:
            calls=0
            halted_status=None
            def call(self,*args):self.calls+=1;return "0x1"
        rows=derive(fixture(),T+30)["rows"]
        r=registry(rows,{"NEW":[("base","0x"+"1"*40)]})
        raw,out=collect_eth(r,T,C(),lambda:T+20,network="base")
        self.assertEqual(raw["chain_id"],8453)
        self.assertTrue(all(x["chain_id"]==8453 for x in raw["labels"].values()))
        self.assertEqual(out["status"],"unavailable")
    def test_public_tag_attribution_separate_from_ownership(self):
        from research.universe_chain import research_labels,attribution
        labels=research_labels();self.assertEqual(len(labels),10)
        a="0xba826fec90cefdf6706858e5fbafcb27a290fbe0";b="0x"+"2"*40
        events=[{"sender":a,"receiver":b,"amount_raw":"1","tx_hash":"tx"}]*2
        r=attribution(events,labels)
        self.assertEqual(r["transfer_transactions"],1)
        self.assertEqual(r["boundary_transactions"],1)
        self.assertEqual(r["tagged_fraction"],1)
        self.assertIsNone(r["exchange_wide_netflow"])
        self.assertIsNone(attribution(events,{})["tagged_fraction"])
    def test_whole_universe_miss_audit_includes_ineligible(self):
        from research.wallet_reaction import HORIZONS
        p=predict(fixture(),{"rows":{}},T+30)
        result={a:{str(h):{"status":"observed","hit_5pct":a=="UNI"} for h in HORIZONS} for a in p["rows"]}
        m=metrics(p,result)["900"]
        self.assertEqual(m["whole_universe"]["n"],4)
        self.assertEqual(m["excluded_or_unscored"]["hits"],1)
        self.assertEqual(m["known_missed_hits"],1)
        self.assertEqual(m["observed_recall"],0)

    def test_l2_equal_block_times_are_valid(self):
        class C:
            calls=0
            halted_status=None
            def call(self,method,params):
                self.calls+=1
                if method=="eth_chainId":return hex(8453)
                if method=="eth_getBlockByNumber":
                    n=100 if params[0]=="finalized" else int(params[0],16)
                    return {"number":hex(n),"hash":"0x"+format(n,"064x"),
                        "parentHash":"0x"+format(n-1,"064x"),"timestamp":hex(T-10)}
                if method=="eth_call":return "0x"+format(18,"064x")
                if method=="eth_getLogs":return []
                raise AssertionError(method)
        rows=derive(fixture(),T+30)["rows"]
        r=registry(rows,{"NEW":[("base","0x"+"1"*40)]})
        raw,out=collect_eth(r,T,C(),lambda:T+20,network="base")
        self.assertEqual(out["rows"]["NEW"]["status"],"observed_provisional")
        self.assertEqual(out["rows"]["NEW"]["tagged_flows"]["flows"]["upbit"]["status"],"no_labels")
        self.assertEqual(len(raw["headers"]),20)
    def test_catalog_cannot_override_known_ethereum_conflict(self):
        rows=derive(fixture(),T+30)["rows"]
        rows["LINK"]["chain"]["status"]="registry_conflict"
        r=registry(rows,{"LINK":[("ethereum","0x"+"1"*40)]})
        self.assertEqual(r["LINK"]["candidates"],[])

    def test_authorized_rpc_only_and_chain_defaults(self):
        from unittest.mock import patch
        from research.universe_chain import rpc_url,EXTRA_EVM
        with patch.dict("os.environ",{},clear=True):
            self.assertIsNone(rpc_url("polygon"))
            self.assertIsNone(rpc_url("bsc"))
            self.assertEqual(EXTRA_EVM["bsc"][0],56)
            self.assertEqual(EXTRA_EVM["avalanche"][0],43114)
        with patch.dict("os.environ",{"SURGE_RPC_POLYGON":"https://example.invalid/key"}):
            self.assertEqual(rpc_url("polygon"),"https://example.invalid/key")
        with patch.dict("os.environ",{"SURGE_RPC_POLYGON":"http://example.invalid"}):
            self.assertIsNone(rpc_url("polygon"))
    def test_base_rotation_covers_all(self):
        rows={str(i):{"candidates":[{"network":"base","address":"0x"+format(i+1,"040x"),"status":"candidate"}]} for i in range(70)}
        plans=[ethereum_plan(rows,i*21600,"base") for i in range(6)]
        self.assertTrue(all(len(p)==12 for p in plans))
        self.assertEqual(len({a for p in plans for a,x in p}),70)
    def test_label_scope_and_largest_logs(self):
        from research.universe_chain import labels_for,large_transfers
        a="0x"+"1"*40;b="0x"+"2"*40
        self.assertEqual(labels_for("polygon"),{})
        self.assertEqual(len(labels_for("base")),1)
        self.assertTrue(all(x["chain_id"]==10 for x in labels_for("optimism").values()))
        rows=[{"sender":a,"receiver":b,"amount_raw":str(n),"tx_hash":"tx","log_index":i} for i,n in enumerate((2,5,3))]
        r=large_transfers(rows,18)
        self.assertEqual(r["gross_raw"],"10")
        self.assertEqual(r["top_logs"][0]["amount_raw"],"5")
        self.assertEqual(r["largest_share"],.5)
    def test_catalog_alias_provenance(self):
        from research.universe_catalog import match
        rows={"LDO":{"name":"Lido DAO"}}
        r,s=match(rows,[{"id":"lido","symbol":"ldo","name":"Lido DAO Token","platforms":{"ethereum":"0x"+"1"*40}}])
        self.assertEqual(s["per_asset"]["LDO"],"alias_candidate")
        self.assertEqual(s["evidence"]["LDO"]["method"],"reviewed_alias_symbol")
    def test_multi_receipt_budget_and_recall(self):
        from research.universe_research_grade import select_many,aggregate
        now=100000;slot=int((now-14400-600)//21600)-1
        rows=[{"pub":(slot-1)*21600+100,"artifact_id":1},{"pub":slot*21600+100,"artifact_id":2}]
        self.assertEqual(len(select_many(rows,now)),2)
        p=predict(fixture(),{"rows":{}},T+30)
        g=grade(p,T+31,T+20000,lambda *a:{},lambda x:None,max_calls=0)
        self.assertEqual(g["calls"],0)
        m=aggregate([g,g])["900"]
        self.assertEqual(m["whole_universe"]["unknown"],2*p["markets"])
        self.assertIsNone(m["observed_recall"])
if __name__=="__main__":unittest.main()
