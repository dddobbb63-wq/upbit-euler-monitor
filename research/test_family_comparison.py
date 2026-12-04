import unittest
from unittest.mock import patch
from research.family_comparison import classify_oi,compare,validate,grade,FAMILIES

T=36000
def row(signals,eligible=True):
    return {"eligible":eligible,"signals":dict(zip(FAMILIES,signals))}
def outcome(hit=True):
    return {"14400":{"status":"observed","hit_5pct":hit,"modeled_net_close_return":.01 if hit else -.01}}
class FamilyComparison(unittest.TestCase):
    def test_oi_screen_and_missing(self):
        self.assertIsNone(classify_oi(None,0))
        self.assertIsNone(classify_oi({"changes":{"4":.1}},None))
        self.assertTrue(classify_oi({"changes":{"4":.05}},.02))
        self.assertFalse(classify_oi({"changes":{"4":.1}},.021))
        self.assertFalse(classify_oi({"changes":{"4":.049}},0))
    def test_matched_support_and_unknown(self):
        p={"rows":{"LINK":row((True,False,True)),"AAVE":row((False,None,False)),
                   "COMP":row((True,True,True),False)}}
        r=compare(p,{"LINK":outcome(),"AAVE":{"14400":{"status":"unknown"}}})
        self.assertEqual(r["baseline"]["hit_rate_bounds"],[.5,1])
        self.assertEqual(r["families"]["okx"]["matched_baseline"]["assets"],["LINK"])
        self.assertEqual(r["families"]["okx"]["missing"]["assets"],["AAVE"])
        self.assertEqual(r["all_family_support"]["assets"],["LINK"])
        self.assertEqual(r["joint_states"]["101"]["hits"],1)
    def test_zero_and_missing_distinct(self):
        p={"rows":{"LINK":row((False,False,False)),"AAVE":row((None,False,False))}}
        r=compare(p,{"LINK":outcome(False),"AAVE":outcome()})
        self.assertEqual(r["families"]["coinbase"]["absent"]["n"],1)
        self.assertEqual(r["families"]["coinbase"]["missing"]["n"],1)
        self.assertEqual(r["families"]["coinbase"]["present"]["hit_rate_bounds"],None)
    def test_outcome_universe(self):
        with self.assertRaises(ValueError):compare({"rows":{"LINK":row((True,True,True))}}, {})
    def test_empty_cohort(self):
        r=compare({"rows":{}},{})
        self.assertEqual(r["baseline"]["n"],0)
        self.assertEqual(r["joint_states"],{})
    def test_publication_and_reproduction(self):
        p={"cutoff":T,"generated_at":T+20,"status":"ready"}
        with patch("research.family_comparison.predict",return_value=p):
            validate({},p,T+30,T+31)
            with self.assertRaises(ValueError):validate({},p,T+19,T+31)
            with self.assertRaises(ValueError):validate({},p,T+601,T+602)
        with patch("research.family_comparison.predict",return_value={}):
            with self.assertRaises(ValueError):validate({},p,T+30,T+31)
    def test_grade_reuses_frozen_wallet_outcomes(self):
        p={"rows":{"LINK":row((True,True,False))},"wallet_prediction":{}}
        with patch("research.family_comparison.wallet_grade",return_value={"outcomes":{"LINK":outcome()}}) as g:
            r=grade(p,T,T+15000)
        g.assert_called_once_with({},T,T+15000)
        self.assertEqual(r["comparison"]["joint_states"]["110"]["hits"],1)
        self.assertFalse(r["promotion_allowed"])

if __name__=="__main__":unittest.main()
