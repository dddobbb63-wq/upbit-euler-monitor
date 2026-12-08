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
