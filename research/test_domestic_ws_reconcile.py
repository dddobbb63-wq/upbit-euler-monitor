import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from research.domestic_ws_reconcile import freeze,reconcile,receipt,grade_receipt
from research.domestic_ws_service import next_smoke_cutoff,recovery_delay,strict_smoke_cutoff
from research.domestic_ws import State
from research.test_domestic_fast import fixture,bars
from research.test_universe_discovery import T
from research.domestic_fast import inventory
from surge.cross_venue import STEP

def inputs():
    rest=fixture()
    s=State(inventory(rest["inventory"]),T-25*STEP)
    s.begin(T-25*STEP)
    for m in s.bars:
        s.bars[m]={k:((k+100)*1000,b) for k,b in bars().items()}
        s.received_at[m]={k:k+101 for k in s.bars[m]}
    return freeze(s,T,T+20),rest

class Reconcile(unittest.TestCase):
    def test_match_and_eligibility(self):
        s,r=inputs();p=reconcile(s,r,T+50)
        self.assertEqual(p["common_bars"],72)
        self.assertEqual(p["matched_bars"],72)
        self.assertEqual(p["full_window_matched_markets"],3)
        self.assertTrue(p["rows"]["NEW"]["eligible"])
        self.assertFalse(p["rows"]["USDT"]["eligible"])
        self.assertFalse(p["promotion_allowed"])
    def test_mismatch_blocks_signal(self):
        s,r=inputs();s["bars"]["KRW-NEW"][-1]["q"]+=100
        p=reconcile(s,r,T+50)
        self.assertEqual(p["mismatch_bars"],1)
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_missing_stream_bar_not_filled(self):
        s,r=inputs();s["bars"]["KRW-NEW"].pop()
        p=reconcile(s,r,T+50)
        self.assertEqual(p["rows"]["NEW"]["rest_only_bars"],1)
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_warmup_required(self):
        s,r=inputs();s["epoch"]=T-STEP
        p=reconcile(s,r,T+50)
        self.assertEqual(p["matched_bars"],72)
        self.assertEqual(p["eligible"],0)
    def test_cutoff_and_inventory_mismatch(self):
        s,r=inputs();s["cutoff"]=T-STEP
        with self.assertRaises(ValueError):reconcile(s,r,T+50)
        s,r=inputs();del s["inventory"]["NEW"]
        with self.assertRaises(ValueError):reconcile(s,r,T+50)
    def test_freeze_before_rest_receipt(self):
        s,r=inputs();r["records"]["NEW"]["received_at"]=T+19
        p=reconcile(s,r,T+50)
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_local_receipt_exclusive_and_mature(self):
        s,r=inputs()
        with TemporaryDirectory() as d:
            path=Path(d)/"r.json";obj=receipt(path,s,r,T+50)
            self.assertFalse(obj["external_attestation"])
            with self.assertRaises(FileExistsError):receipt(path,s,r,T+51)
            with self.assertRaises(ValueError):grade_receipt(obj,T+60)
            g=grade_receipt(obj,T+20000,fetch=lambda *a:{},sleep=lambda _:None)
            self.assertEqual(g["grade"]["calls"],3)
            self.assertFalse(g["external_attestation"])
            obj["published_at"]+=1
            with self.assertRaises(ValueError):grade_receipt(obj,T+20000)
    def test_recovery_policy_and_cutoff(self):
        self.assertEqual(next_smoke_cutoff(T+20),T+STEP)
        self.assertEqual(next_smoke_cutoff(T+STEP-10),T+2*STEP)
        self.assertEqual([recovery_delay(i,True) for i in range(4)],[30,60,120,None])
        self.assertIsNone(recovery_delay(0,False))
    def test_caution_drift_is_market_local(self):
        s,r=inputs();s["inventory"]["NEW"]["status"]="caution"
        p=reconcile(s,r,T+50)
        self.assertEqual(p["inventory_metadata_changed"],["NEW"])
        self.assertEqual(p["matched_bars"],72)
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_listing_add_remove_is_explicit(self):
        s,r=inputs()
        del s["inventory"]["NEW"];del s["bars"]["KRW-NEW"]
        s["inventory"]["OLD"]={"name":"Old","market":"KRW-OLD","status":"inventory_ready"}
        s["bars"]["KRW-OLD"]=[]
        p=reconcile(s,r,T+50)
        self.assertEqual(p["inventory_added"],["NEW"])
        self.assertEqual(p["inventory_removed"],["OLD"])
        self.assertEqual(p["matched_bars"],48)
        self.assertFalse(p["rows"]["NEW"]["eligible"])
    def test_no_empty_window_match(self):
        s,r=inputs();s["bars"]["KRW-NEW"]=[];r["records"]["NEW"]["raw"]=[]
        p=reconcile(s,r,T+50)
        self.assertFalse(p["rows"]["NEW"]["full_window_matched"])
    def test_partial_rest_receipt_rejected(self):
        s,r=inputs();r["records"]["USDT"]={"market":"KRW-USDT","status":"deadline"};r["calls"]=3
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):receipt(Path(d)/"r.json",s,r,T+50)
    def test_local_receipt_timestamp_must_precede_freeze(self):
        s,r=inputs();s["bars"]["KRW-NEW"][-1]["local_received_at"]=T+21
        with self.assertRaises(ValueError):reconcile(s,r,T+50)

    def test_strict_receipt_rejects_global_discrepancy(self):
        s,r=inputs();s["bars"]["KRW-USDT"][-1]["q"]+=100
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):receipt(Path(d)/"r.json",s,r,T+50)
        s,r=inputs();s["invalid"]=1
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):receipt(Path(d)/"r.json",s,r,T+50)

    def test_strict_smoke_target_has_entire_warmup(self):
        for epoch in (T,T+0.25,T+STEP-1,T+STEP):
            target=strict_smoke_cutoff(epoch)
            self.assertEqual(target%STEP,0)
            self.assertGreaterEqual(target-24*STEP,epoch)
            self.assertLessEqual(target-epoch,25*STEP)

if __name__=="__main__":unittest.main()
