import unittest
from surge.frozen_hypothesis_comparison import classify,plan,evaluate,aggregate
from surge.market import iso
class HypothesisTests(unittest.TestCase):
    def test_day_spread_audit_budget(self):
        from surge.frozen_hypothesis_comparison import select_audit_cohorts
        v=[{'report':{'as_of':i*3600},'receipt':{'artifact_id':i+1}} for i in range(24*20)]
        chosen=select_audit_cohorts(v)
        t=[x['report']['as_of'] for x in chosen]
        self.assertEqual(len(t),24)
        self.assertEqual(len(set(t)),24)
        self.assertEqual(t[-12:],[x['report']['as_of'] for x in v[-12:]])
        self.assertGreaterEqual(len({x//86400 for x in t}),10)
        with self.assertRaises(ValueError):select_audit_cohorts(v+[v[0]])

    def row(self,m="KRW-A",score=10):
        return {"market":m,"score":score,"signal_eligible":True,"trade_warning":False,"market_alerts":[],
          "as_of_utc":iso(3600),"filters":{"liquidity":"pass","chase":"pass","reliability":"pass","market_warning":"pass"},
          "forecast":{"version":2,"surge_4h":score},
          "data_quality":{k:{"contiguous":30,"unverified_intervals":0} for k in ("day","h4","h1","m15")},
          "timeframes":{"day":{"median_value20":200e6},"h4":{"rvol20":6,"return_1":.06},
            "h1":{"rvol20":2,"return_1":.01,"obv_trend20":.2,"cmf":.1},
            "m15":{"return_1":.01,"rvol20":2}},
          "trade_flow":{"status":"verified","start_utc":iso(0),"end_utc":iso(3600),"buy_value_share":.6,"cvd_krw":1000}}
    def test_signed_and_proxy(self):
        r=self.row();f=classify(r)
        self.assertTrue(f["signed_accumulation"]);self.assertTrue(f["continuation_proxy"])
        r["trade_flow"]["end_utc"]=iso(7200)
        self.assertIsNone(classify(r)["signed_accumulation"])
    def test_unknown_and_warning(self):
        r=self.row();r["data_quality"]["h1"]["unverified_intervals"]=1
        self.assertIsNone(classify(r)["signed_accumulation"])
        r["trade_warning"]=True
        self.assertTrue(all(x is None for x in classify(r).values()))
    def test_low_liquidity_never_promoted(self):
        r=self.row();r["filters"]["liquidity"]="low";r["signal_eligible"]=False
        a=evaluate(plan([r]),{"KRW-A":"positive"},{"KRW-A":.05})["families"]["low_liquidity_expansion"]
        self.assertEqual(a["diagnostic_positive_flags_by_outcome"],{"positive":1})
        self.assertEqual(a["hypothesis"]["n"],1)
        self.assertEqual(a["common_eligible_pool"],0)
        self.assertEqual(a["scope"],"low_liquidity_research_only")
        self.assertFalse(a["promotion_allowed"])
    def test_equal_budget_unknown_and_aggregate(self):
        a,b=self.row("KRW-A",20),self.row("KRW-B",10)
        a["trade_flow"]["buy_value_share"]=.4
        r=evaluate(plan([a,b]),{"KRW-A":"unknown","KRW-B":"positive"},{"KRW-B":.05})
        f=r["families"]["signed_accumulation"]
        self.assertEqual(f["hypothesis"]["picks"],["KRW-B"])
        self.assertEqual(f["baseline"]["picks"],["KRW-A"])
        self.assertEqual(f["paired_hit_delta_bounds"],[0,1])
        self.assertIsNone(f["paired_return_delta_sum"])
        self.assertEqual(f["paired_return_count"],0)
        s=aggregate([{"as_of":3600,"hypothesis_comparison":r}])
        self.assertEqual(s["families"]["signed_accumulation"]["sample_gate"],"insufficient")
        self.assertFalse(s["promotion_allowed"])
    def test_objective_baseline_and_paired_returns(self):
        a,b=self.row("KRW-A",20),self.row("KRW-B",10)
        a["trade_flow"]["buy_value_share"]=.4
        a["forecast"]["surge_4h"]=80;b["forecast"]["surge_4h"]=60
        f=evaluate(plan([a,b]),{"KRW-A":"negative","KRW-B":"positive"},{"KRW-A":-.02,"KRW-B":.03})["families"]["signed_accumulation"]
        self.assertEqual(f["baseline_order"],"surge_4h_v2")
        self.assertAlmostEqual(f["paired_return_delta_sum"],.05)
        self.assertEqual(f["paired_return_count"],1)
    def test_low_liquidity_chase_and_reliability_gates(self):
        r=self.row();r["filters"]["liquidity"]="low";r["signal_eligible"]=False
        r["filters"]["chase"]="already_moved"
        self.assertIsNone(classify(r)["low_liquidity_expansion"])
    def test_outcome_subset_rejected(self):
        with self.assertRaises(ValueError):evaluate(plan([self.row()]),{}, {})
    def test_duplicates(self):
        with self.assertRaises(ValueError):plan([self.row(),self.row()])
