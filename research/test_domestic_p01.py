import unittest
from copy import deepcopy
from datetime import datetime, timezone
from urllib.error import HTTPError

from research.domestic_fast import MODE, RULES, predict
from research.domestic_signal_ledger import evaluate, same_prediction, validate
from research.domestic_ws import State
from research.domestic_ws_parity import compare, freeze
from surge.cross_venue import Bar, STEP


def receipt(cutoff, pub, aid=1, enabled=("domestic", "accelerated")):
    return {"publication": pub, "run_id": aid, "artifact_id": aid,
            "prediction": {"cutoff": cutoff, "rows": {"CKB": {
                "market": "KRW-CKB", "alerts": {r: r in enabled for r in RULES}}}}}


def track(venue, market, begin, end):
    return {t: Bar(t, 1.68, 1.80, 1.64, 1.72, 10., 17.)
            for t in range(begin, end, STEP)}


def raw(market, t, price=1.64):
    return {"market": market, "candle_date_time_utc": datetime.fromtimestamp(t, timezone.utc).isoformat(),
            "opening_price": price, "high_price": price, "low_price": price, "trade_price": price,
            "candle_acc_trade_volume": 10, "candle_acc_trade_price": round(price*10, 2)}


class SignalLedger(unittest.TestCase):
    def test_ckb_unmatched_cutoff_after_publication(self):
        t = 1796481600
        a = evaluate([receipt(t, t+82)], t+15000, fetch=track, sleep=lambda n: None)
        self.assertEqual(a["requests"], 1)
        self.assertEqual([r["status_4h"] for r in a["records"]], ["hit", "hit"])
        self.assertTrue(all(r["entry"] == t+300 for r in a["records"]))

    def test_pending_skip_duplicate_and_overlap(self):
        t = 1796481600
        a = evaluate([receipt(t, t+82), receipt(t, t+99, 2), receipt(t+300, t+370, 3),
                      receipt(t+15000, t+15020, 4), receipt(t+600, t+700, 5, ())],
                     t+15050, fetch=track, sleep=lambda n: None)
        self.assertEqual(a["requests"], 1)
        self.assertEqual(len(a["records"]), 6)
        self.assertEqual(a["counts_4h"]["raw"]["domestic"], {"hit": 1, "pending": 2})
        self.assertNotIn(2, {r["run_id"] for r in a["records"]})
        self.assertFalse(next(r for r in a["records"] if r["run_id"] == 3)["first_nonoverlap"])

    def test_restriction_stops_fetch_and_is_unknown(self):
        def blocked(*args):
            raise HTTPError("https://api.upbit.com", 429, "limited", {}, None)
        a = evaluate([receipt(300, 320), receipt(600, 630, 2)], 20000, fetch=blocked, sleep=lambda n: None)
        self.assertEqual((a["requests"], a["halted"]), (1, 429))
        self.assertEqual({r["reason"] for r in a["records"]}, {"upbit_http", "rate_or_access_halt"})

    def test_known_miss_distinct_from_partial_price_path(self):
        def flat(v, m, b, e):
            return {t: Bar(t, 1.68, 1.69, 1.65, 1.66, 10., 17.) for t in range(b, e, STEP)}
        rep = evaluate([receipt(300, 320)], 20000, fetch=flat, sleep=lambda n: None)
        self.assertEqual({r["status_4h"] for r in rep["records"]}, {"miss"})
        rep = evaluate([receipt(300, 320)], 20000, fetch=lambda *args: {}, sleep=lambda n: None)
        self.assertEqual({r["status_4h"] for r in rep["records"]}, {"unknown"})

    def test_prediction_float_roundoff_never_weakens_signal_identity(self):
        a = {"source_sha256": "same", "rows": {"CKB": {"alerts": {"domestic": True},
                                    "features": {"quote_ratio": 3.82, "prior_high": 1.65}}}}
        b = deepcopy(a)
        b["rows"]["CKB"]["features"]["quote_ratio"] += 1e-15
        self.assertTrue(same_prediction(a, b))
        b["rows"]["CKB"]["alerts"]["domestic"] = False
        self.assertFalse(same_prediction(a, b))
        b = deepcopy(a)
        b["rows"]["CKB"]["features"]["prior_high"] += 1e-15
        self.assertFalse(same_prediction(a, b))

    def test_tampered_late_start_cannot_be_validated(self):
        s = {"cutoff": 300, "capture_status": "late_start", "calls": 0, "halted": None}
        p = predict(s, 451)
        self.assertEqual(p["mode"], MODE)
        with self.assertRaises(ValueError):
            validate(s, {**p, "rows": {"CKB": {}}}, 453, 600)
        with self.assertRaises(ValueError):
            validate(s, p, 601, 600)


class WebSocketParity(unittest.TestCase):
    def test_coverage_states_and_market_keys(self):
        ws = {"KRW-A": Bar(300,1.64,1.64,1.64,1.64,10,16.4), "KRW-B": None,
              "KRW-C": None, "KRW-D": Bar(300,1.65,1.65,1.65,1.65,10,16.5), "KRW-Z": None}
        rs = {"cutoff": 600, "capture_status": "collected", "calls": 5, "halted": None,
              "records": {x: {"market": f"KRW-{x}", "status": "received", "received_at": 640,
                               "raw": [raw(f"KRW-{x}",300)] if x!="C" else []} for x in "ABCDE"}}
        result = compare(ws, rs, 600)
        self.assertEqual(result["counts"], {"matched":1,"missing_stream":1,"both_no_observation":1,
                                            "mismatch":1,"not_subscribed":1,"rest_unverified":1})
        self.assertAlmostEqual(result["matched_fraction_of_rest_observed"],1/3)

    def test_freeze_excludes_open_bucket_and_rejects_reconnect(self):
        state = State({"CKB":{"market":"KRW-CKB"}}, 201)
        state.begin(201)
        bar = Bar(300,1.64,1.64,1.64,1.64,10,16.4)
        state.bars["KRW-CKB"] = {300:(325000,bar), 600:(610000,"not closed")}
        self.assertEqual(freeze(state,600,620),{"KRW-CKB":bar})
        state.disconnect()
        with self.assertRaises(ValueError):
            freeze(state,600,620)
        state.begin(500)
        with self.assertRaises(ValueError):
            freeze(state,600,620)
        with self.assertRaises(ValueError):
            compare({}, {"cutoff":900,"capture_status":"collected"},600)

    def test_strict_parity_and_timestamp_chronology(self):
        ws={"KRW-A":Bar(300,1.64,1.64,1.64,1.64,10,16.4)}
        rs={"cutoff":600,"capture_status":"collected","calls":2,"halted":None,
            "records":{"A":{"market":"KRW-A","status":"received","received_at":640,
                            "raw":[raw("KRW-A",300)]}}}
        self.assertEqual(compare(ws,rs,600,frozen_at=620)["parity_verdict"],"pass")
        self.assertEqual(compare(ws,rs,600,frozen_at=641)["parity_verdict"],"partial_or_unverified")
        rs["records"]["A"]["raw"]=[raw("KRW-A",300,1.65)]
        result=compare(ws,rs,600,frozen_at=620)
        self.assertEqual(result["parity_verdict"],"partial_or_unverified")
        self.assertIn("KRW-A",result["discrepancies"])
    def test_local_receive_timestamp_kept_separate(self):
        from research.test_domestic_ws import event,state
        from research.test_universe_discovery import T
        s=state()
        self.assertTrue(s.ingest(event(),T+20))
        self.assertEqual(s.bars["KRW-NEW"][T][0],(T+10)*1000)
        self.assertEqual(s.received_at["KRW-NEW"][T],T+20)
        self.assertTrue(s.ingest(event(),T+25))
        self.assertEqual(s.received_at["KRW-NEW"][T],T+20)
        s.begin(T+30)
        self.assertEqual(s.received_at["KRW-NEW"],{})
