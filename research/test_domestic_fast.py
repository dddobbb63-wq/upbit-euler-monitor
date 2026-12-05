import unittest
from research.domestic_fast import features,rules,inventory,collect,predict,order,MAX_LAG
from research.domestic_fast_grade import compare,grade,miss_attribution
from research.test_universe_discovery import T,domestic
from surge.cross_venue import Bar,STEP,iso
from research.wallet_reaction import HORIZONS
from urllib.error import HTTPError

def bars():
    b={}
    for k in range(T-24*STEP,T,STEP):
        recent=k>=T-3*STEP
        b[k]=Bar(k,100,102,99,101 if recent else 100,30 if recent else 10,3000 if recent else 1000)
    return b

def fixture():
    raw=[domestic("NEW","New Project"),domestic("UNI","Uniswap",True),domestic("USDT","Tether")]
    inv=inventory(raw)
    records={}
    for a,r in inv.items():
        rows=[{"market":r["market"],"candle_date_time_utc":iso(b.t),"opening_price":b.o,
            "high_price":b.h,"low_price":b.l,"trade_price":b.c,"candle_acc_trade_volume":b.v,
            "candle_acc_trade_price":b.q} for b in bars().values()]
        records[a]={"market":r["market"],"status":"received","raw":rows,"received_at":T+30}
    return {"cutoff":T,"inventory":raw,"inventory_received_at":T+10,"records":records,"calls":4,"halted":None}

class DomesticFast(unittest.TestCase):
    def test_independent_signal(self):
        f=features(bars(),T)
        self.assertAlmostEqual(f["return_15m"],.01)
        self.assertEqual(f["quote_acceleration"],3)
        self.assertEqual(rules(f),{"domestic":True,"accelerated":True,"breakout":False})
    def test_no_future_bar(self):
        b=bars();b[T]=Bar(T,100,1000,100,1000,100000,1000000)
        self.assertEqual(features(b,T),features(bars(),T))
    def test_missing_recent_turnover_not_zero(self):
        b=bars();del b[T-2*STEP]
        f=features(b,T)
        self.assertTrue(rules(f)["domestic"])
        self.assertIsNone(rules(f)["accelerated"])
    def test_high_excludes_recent_window(self):
        b=bars();b[T-STEP]=Bar(T-STEP,100,200,99,103,30,3000)
        f=features(b,T)
        self.assertEqual(f["prior_high"],102)
        self.assertTrue(f["breakout"])
        self.assertTrue(rules(f)["breakout"])
    def test_all_listings_no_caution_promotion(self):
        p=predict(fixture(),T+50)
        self.assertEqual(p["markets"],3)
        self.assertTrue(p["rows"]["NEW"]["alerts"]["domestic"])
        self.assertFalse(p["rows"]["USDT"]["alerts"]["domestic"])
        self.assertFalse(p["promotion_allowed"])
    def test_missing_ledger_rejected(self):
        s=fixture();del s["records"]["NEW"]
        with self.assertRaises(ValueError):predict(s,T+50)
    def test_late_and_stale(self):
        s=fixture();s["records"]["NEW"]["received_at"]=T+MAX_LAG+1
        p=predict(s,T+MAX_LAG+1)
        self.assertEqual(p["status"],"stale_or_empty")
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_rate_halt_no_retry(self):
        calls=[]
        def req(v,path,**params):
            calls.append(path)
            if path=="/market/all":return fixture()["inventory"]
            raise HTTPError("https://example.invalid",429,"limited",{},None)
        s=collect(lambda:T+20,req,lambda _:None,workers=1)
        self.assertEqual(s["calls"],2)
        self.assertEqual(s["halted"],429)
        self.assertEqual(len(s["records"]),3)
    def test_full_universe_rotation(self):
        a=[str(i) for i in range(304)]
        self.assertEqual(set(order(a,T)),set(a))
    def test_grade_unknown_and_miss(self):
        p=predict(fixture(),T+50)
        g=grade(p,T+55,T+20000,fetch=lambda *a:{},sleep=lambda _:None)
        self.assertEqual(g["calls"],3)
        self.assertEqual(g["metrics"]["900"]["whole_universe"]["unknown"],3)
        out={a:{str(h):{"status":"observed","hit_5pct":a=="USDT"} for h in HORIZONS} for a in p["rows"]}
        m=compare(p,out)["900"]
        self.assertEqual(m["domestic"]["known_missed_hits"],1)
        self.assertEqual(m["domestic"]["recall_bounds"],[0,0])
    def test_matched_comparison_rejects_wrong_cutoff(self):
        p=predict(fixture(),T+50)
        out={a:{str(h):{"status":"unknown"} for h in HORIZONS} for a in p["rows"]}
        with self.assertRaises(ValueError):compare(p,out,{"cutoff":T-STEP,"rows":p["rows"]})

    def test_late_start_zero_requests(self):
        calls=[]
        s=collect(lambda:T+MAX_LAG-5,lambda *a,**k:calls.append(a),lambda _:None)
        self.assertEqual(s["capture_status"],"late_start")
        self.assertEqual(calls,[])
        self.assertEqual(predict(s,T+MAX_LAG-5)["status"],"late_start")
        self.assertIsNone(predict(s,T+MAX_LAG-5)["markets"])
    def test_inventory_failure_is_not_empty_market(self):
        def req(*a,**k):raise HTTPError("https://example.invalid",429,"limit",{},None)
        s=collect(lambda:T+20,req,lambda _:None)
        self.assertEqual(s["calls"],1)
        self.assertEqual(s["halted"],429)
        self.assertEqual(predict(s,T+20)["status"],"inventory_unavailable")
    def test_partial_is_not_ready(self):
        s=fixture();s["records"]["USDT"]={"market":"KRW-USDT","status":"deadline"};s["calls"]=3
        p=predict(s,T+50)
        self.assertEqual(p["status"],"partial")
        self.assertEqual(p["received_markets"],2)
        self.assertAlmostEqual(p["coverage_fraction"],2/3)
    def test_global_gate_rate_and_halt(self):
        from research.domestic_fast import RequestGate,PACE
        now=[T+20]
        def sleep(n):now[0]+=n
        g=RequestGate(T,lambda:now[0],sleep)
        self.assertIsNone(g.acquire());first=now[0]
        self.assertIsNone(g.acquire())
        self.assertAlmostEqual(now[0]-first,PACE,places=5)
        g.halt(429)
        self.assertEqual(g.acquire(),"venue_halted")
        self.assertEqual(g.calls,3)
    def test_all_markets_parallel_capture(self):
        import threading
        raw=[domestic("X"+str(i),"Project "+str(i)) for i in range(304)]
        calls=[];lock=threading.Lock()
        def req(v,path,**params):
            if path=="/market/all":return raw
            with lock:calls.append(params["market"])
            return []
        s=collect(lambda:T+20,req,lambda _:None)
        self.assertEqual(len(set(calls)),304)
        self.assertEqual(s["calls"],305)
        self.assertEqual(len(s["records"]),304)
    def test_call_count_tampering_rejected(self):
        s=fixture();s["calls"]=3
        with self.assertRaises(ValueError):predict(s,T+50)
    def test_validation_aligns_without_stale_cutoff(self):
        from research.domestic_fast import validation_delay,cutoff_at
        self.assertEqual(validation_delay(T+20),0)
        delay=validation_delay(T+200)
        self.assertEqual(cutoff_at(T+200+delay),T+STEP)
        self.assertEqual(validation_delay(T+200+delay),0)
    def test_miss_attribution_full_universe(self):
        p=predict(fixture(),T+50)
        out={a:{str(h):{"status":"observed","hit_5pct":True} for h in HORIZONS} for a in p["rows"]}
        r=miss_attribution(p,out)["900"]["domestic"]
        self.assertEqual(r["known_missed_count"],2)
        self.assertEqual(r["by_reason"]["selected"]["positive"],1)
        self.assertEqual(r["by_reason"]["inventory_caution"]["positive"],1)
        self.assertEqual(r["by_reason"]["inventory_excluded_reference_or_peg"]["positive"],1)
    def test_miss_attribution_unknown_not_negative(self):
        p=predict(fixture(),T+50)
        out={a:{str(h):{"status":"unknown"} for h in HORIZONS} for a in p["rows"]}
        r=miss_attribution(p,out)["900"]["domestic"]
        self.assertEqual(r["known_missed_count"],0)
        self.assertEqual(r["unknown_count"],3)
        self.assertRaises(ValueError,miss_attribution,p,{})
    def test_miss_attribution_rule_and_data(self):
        p=predict(fixture(),T+50)
        r=p["rows"]["NEW"]
        r["alerts"]["domestic"]=False;r["signals"]["domestic"]=False
        out={a:{str(h):{"status":"observed","hit_5pct":True} for h in HORIZONS} for a in p["rows"]}
        self.assertEqual(miss_attribution(p,out)["900"]["domestic"]["by_reason"]["rule_rejected"]["positive"],1)
        r["eligible"]=False;r["data_status"]="insufficient"
        self.assertEqual(miss_attribution(p,out)["900"]["domestic"]["by_reason"]["data_insufficient"]["positive"],1)
        r["eligible"]=True;r["data_status"]="ready";r["signals"]["domestic"]=None
        self.assertEqual(miss_attribution(p,out)["900"]["domestic"]["by_reason"]["feature_missing"]["positive"],1)
if __name__=="__main__":unittest.main()
