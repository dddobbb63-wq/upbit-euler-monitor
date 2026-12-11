import unittest
from research.domestic_fast import features,rules,inventory,collect,predict,order,MAX_LAG
from research.domestic_fast_grade import compare,grade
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
    def test_scheduled_alignment_preserves_missed_cutoff(self):
        from research.domestic_fast import capture_timing,timed_capture,validation_delay
        # Pick a non-fixed cutoff whose successor is also non-fixed.
        t=T
        while t%21600==5700 or (t+STEP)%21600==5700:t+=STEP
        now=[t+200]
        def sleep(n):now[0]+=n
        def capture(clock,sleep):
            from research.domestic_fast import cutoff_at
            return {"cutoff":cutoff_at(clock()),"capture_status":"received"}
        self.assertEqual(capture_timing(now[0],False)["status"],"late_start")
        s,timing=timed_capture(True,lambda:now[0],sleep,capture)
        self.assertEqual(s["cutoff"],t+STEP)
        self.assertEqual(timing["initial_cutoff"],t)
        self.assertTrue(timing["missed_initial_cutoff"])
        self.assertEqual(validation_delay(now[0]),0)
    def test_fixed_cutoffs_never_relabelled(self):
        from research.domestic_fast import capture_timing
        fixed=T-T%21600+5700
        for t in (fixed-STEP,fixed):
            p=capture_timing(t+200,True)
            self.assertEqual(p["status"],"late_start")
            self.assertEqual(p["planned_cutoff"],t)
            self.assertEqual(p["wait_seconds"],0)
    def test_oversleep_does_not_capture_wrong_window(self):
        from research.domestic_fast import timed_capture
        t=T
        while t%21600==5700 or (t+STEP)%21600==5700:t+=STEP
        now=[t+200];calls=[]
        def sleep(n):now[0]+=n+STEP
        s,timing=timed_capture(True,lambda:now[0],sleep,lambda **k:calls.append(k))
        self.assertEqual(s["capture_status"],"late_start")
        self.assertEqual(s["calls"],0)
        self.assertEqual(calls,[])
if __name__=="__main__":unittest.main()
