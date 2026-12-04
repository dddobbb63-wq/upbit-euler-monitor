import unittest
from unittest.mock import patch
from research.aligned_coverage import coverage, inspect, ASSETS, STEP, plan

T=36000
def full(hours=1):
    return {t:(100.,101.) for t in range(T-hours*3600,T,STEP)}

class AlignedCoverage(unittest.TestCase):
    def test_complete(self):
        r=coverage(full(),full(),T,1)
        self.assertEqual(r["status"],"complete")
        self.assertEqual(r["matched_observed"],12)
        self.assertAlmostEqual(r["strict_spot_return"],.01)
    def test_interior_gap_not_strict(self):
        s=full()
        del s[T-2*STEP]
        r=coverage(s,full(),T,1)
        self.assertEqual(r["status"],"endpoint_only")
        self.assertEqual(r["spot_missing"],[T-2*STEP])
        self.assertIsNone(r["strict_spot_return"])
        self.assertIsNone(r["strict_perp_return"])
        self.assertAlmostEqual(r["endpoint_spot_return"],.01)
    def test_missing_boundary_no_gap(self):
        s=full()
        del s[T-STEP]
        r=coverage(s,full(),T,1)
        self.assertEqual(r["status"],"boundary_missing")
        self.assertIsNone(r["endpoint_spot_return"])
        self.assertIsNone(r["endpoint_return_gap"])
    def test_future_and_older_bars_excluded(self):
        s=full()
        s[T]=(1.,1000.)
        s[T-3900]=(1.,1000.)
        r=coverage(s,full(),T,1)
        self.assertEqual(r["spot_observed"],12)
        self.assertAlmostEqual(r["endpoint_spot_return"],.01)
    def test_four_hour_coverage(self):
        r=coverage(full(4),full(4),T,4)
        self.assertEqual(r["expected"],48)
        self.assertEqual(r["matched_observed"],48)
    def test_bad_window(self):
        with self.assertRaises(ValueError):
            coverage(full(),full(),T+1,1)
    def test_one_malformed_asset_does_not_erase_others(self):
        source={"cutoff":T,"calls":1,"listing":{},
                "rows":{a:{k:{"asset":a} for k in plan(a,T)} for a in ASSETS}}
        def fake_data(r,v,p,params,t,now):
            if "asset" not in r:
                return []
            if r["asset"]==ASSETS[0] and "candles" in p and v=="upbit":
                raise ValueError("malformed")
            return []
        with patch("research.aligned_coverage.data",side_effect=fake_data),patch("research.aligned_coverage.listing",return_value={}),patch("research.aligned_coverage.mapped",return_value="provisional_mapping"),patch("research.aligned_coverage.okx_contract",return_value=True),patch("research.aligned_coverage.normalize",return_value={}),patch("research.aligned_coverage.perp_bars",return_value={}):
            report=inspect(source,T+1)
        self.assertEqual(report["rows"][ASSETS[0]]["errors"]["spot"],"ValueError")
        self.assertIsNone(report["rows"][ASSETS[0]]["windows"])
        self.assertEqual(report["rows"][ASSETS[1]]["status"],"coverage_observed")
        self.assertFalse(report["promotion_allowed"])

if __name__=="__main__":
    unittest.main()
