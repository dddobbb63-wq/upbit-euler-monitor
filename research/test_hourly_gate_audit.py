import unittest
from research.hourly_gate_audit import audit

def row(market="KRW-X", **changes):
    r = {"market": market, "score": 20, "raw_score": 35, "signal": False,
         "signal_eligible": False,
         "filters": {"liquidity": "low", "market_warning": "pass",
                     "chase": "pass", "reliability": "pass"},
         "timeframes": {"h4": {"rvol20": 12, "return_1": .04}}}
    r.update(changes)
    return r

class GateAudit(unittest.TestCase):
    def test_low_liquidity_context_is_not_signal(self):
        result = audit([row()])
        self.assertEqual(result["counts"]["low_liquidity_context"], 1)
        self.assertFalse(result["records"][0]["promotion_allowed"])
        self.assertFalse(result["outcomes_evaluated"])

    def test_unknown_not_imputed(self):
        r = audit([row(timeframes={"h4": {"rvol20": None, "return_1": .04}})])
        self.assertIsNone(r["records"][0]["h4_context"])
        self.assertEqual(r["counts"]["low_liquidity_context"], 0)

    def test_warning_and_chase_do_not_bypass(self):
        for gate, val in (("market_warning", "caution"), ("chase", "already_moved"),
                          ("reliability", "insufficient")):
            r = row()
            r["filters"][gate] = val
            a = audit([r])["records"][0]
            self.assertFalse(a["low_liquidity_context"])
            self.assertIn(gate, a["blockers"])

    def test_penalty_crossing_and_full_denominator(self):
        a = audit([row(raw_score=60, score=45), row("KRW-Y", raw_score=54)])
        self.assertEqual(a["markets"], 2)
        self.assertEqual(a["counts"]["raw_threshold_lost_after_penalty"], 1)
        self.assertEqual(a["counts"]["block:liquidity"], 2)

    def test_duplicate_and_invalid_universe_rejected(self):
        for rows in ([], [row(), row()], [row("BTC-X")]):
            with self.assertRaises(ValueError):
                audit(rows)

    def test_nonfinite_and_missing_gate_fail_closed(self):
        r = row(timeframes={"h4": {"rvol20": float("inf"), "return_1": .04}})
        del r["filters"]["reliability"]
        a = audit([r])["records"][0]
        self.assertIsNone(a["h4_context"])
        self.assertFalse(a["low_liquidity_context"])
        self.assertIn("reliability", a["blockers"])

    def test_liquidity_tiers_and_verified_expansion(self):
        r = row(timeframes={"day":{"median_value20":220_000_000},
                            "h4":{"rvol20":12,"return_1":.04}},
                data_quality={"h4":{"contiguous":21,"unverified_intervals":0}})
        a = audit([r])
        e = a["records"][0]["liquidity_evidence"]
        self.assertEqual(e["liquidity_tier"],"100m_to_under_500m")
        self.assertTrue(e["h4_expansion_context"])
        self.assertEqual(e["execution_cost_status"],"unverified")
        self.assertEqual(a["counts"]["low_liquidity_h4:expansion"],1)
        self.assertFalse(e["promotion_allowed"])

    def test_unverified_history_never_becomes_verified_expansion(self):
        r = row(data_quality={"h4":{"contiguous":20,"unverified_intervals":0}})
        e = audit([r])["records"][0]["liquidity_evidence"]
        self.assertIsNone(e["h4_expansion_context"])
        self.assertEqual(e["liquidity_tier"],"unknown")
        r["data_quality"]["h4"]["contiguous"]=21
        r["aggregate_mismatches"]=[{"parent":"h4"}]
        self.assertIsNone(audit([r])["records"][0]["liquidity_evidence"]["h4_expansion_context"])

    def test_tier_boundaries(self):
        for value,tier in ((99_999_999,"under_100m"),(100_000_000,"100m_to_under_500m"),
                           (499_999_999,"100m_to_under_500m"),(500_000_000,"500m_or_more"),
                           (-1,"unknown"),(float("inf"),"unknown")):
            r=row(timeframes={"day":{"median_value20":value}})
            self.assertEqual(audit([r])["records"][0]["liquidity_evidence"]["liquidity_tier"],tier)
