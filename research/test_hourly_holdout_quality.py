import unittest
from research.hourly_holdout_quality import audit, bounds

def row(issued=10, known=8, unknown=2, hits=3, misses=5):
    return dict(signals_issued=issued, labelled_signals=known, unlabelled_signals=unknown,
                true_positives=hits, false_positives=misses)

class QualityTests(unittest.TestCase):
    def test_bounds(self):
        b = bounds(row())
        self.assertEqual(b["known_precision"], 3/8)
        self.assertEqual(b["precision_lower"], .3)
        self.assertEqual(b["precision_upper"], .5)
    def test_no_labels(self):
        b = bounds(row(4, 0, 4, 0, 0))
        self.assertIsNone(b["known_precision"])
        self.assertEqual((b["precision_lower"], b["precision_upper"]), (0, 1))
    def test_empty(self):
        self.assertIsNone(bounds(row(0, 0, 0, 0, 0))["precision_upper"])
    def test_bad_counts(self):
        for bad in (row(9), row(hits=4), row(unknown=-1), row(known=True)):
            with self.assertRaises(ValueError):
                bounds(bad)
    def test_report_is_not_promotable(self):
        ranking = dict(row(), opportunities=20, labelled_opportunities=10)
        target = {"baseline": {"ranking": ranking, "threshold_alerts": row()},
                  "forecast_comparison": {"rankings": {"objective_rank": row()}}}
        report = {"as_of_utc": "2026-12-08T21:00:00Z", "status": "insufficient_data",
                  "archived": {"scheduled_hours": 100, "observed_signal_hours": 10,
                               "splits": {"holdout": {"targets": {"4h_5pct": target}}}}}
        result = audit(report)
        self.assertEqual(result["archive_window_observation_fraction"], .1)
        self.assertEqual(result["universe_label_coverage"], .5)
        self.assertFalse(result["promotion_allowed"])
        self.assertFalse(result["matched_support_verified"])

if __name__ == "__main__":
    unittest.main()
