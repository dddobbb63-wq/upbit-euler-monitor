import unittest
from unittest.mock import patch
from subprocess import CalledProcessError
from research.sparse_auto import slot,first_in_slot,capture,PERIOD,utc_iso

T=PERIOD*100
class SparseAutoTests(unittest.TestCase):
    def test_fixed_slots(self):
        self.assertIsNone(slot(T+59))
        self.assertEqual(slot(T+60),T)
        self.assertEqual(slot(T+480),T)
        self.assertIsNone(slot(T+481))
        self.assertIsNone(slot(T+3600+60))
    def test_earliest_attempt_only(self):
        rows=[{'created_at':utc_iso(T+80),'id':2},{'created_at':utc_iso(T+70),'id':1},
              {'created_at':utc_iso(T-1),'id':0},{'created_at':utc_iso(T+1000),'id':3}]
        self.assertTrue(first_in_slot(rows,1,T,T+100))
        self.assertFalse(first_in_slot(rows,2,T,T+100))
        self.assertFalse(first_in_slot([],1,T,T+100))
    def test_ties_deterministic(self):
        rows=[{'created_at':utc_iso(T+80),'id':2},{'created_at':utc_iso(T+80),'id':1}]
        self.assertTrue(first_in_slot(rows,1,T,T+100))
    def test_capture_fails_closed_before_market_calls(self):
        with patch('research.sparse_auto.collect') as c:
            with self.assertRaises(ValueError):capture(T,T+481)
            with patch('research.sparse_auto.code_parity',side_effect=CalledProcessError(1,'git')):
                with self.assertRaises(CalledProcessError):capture(T,T+120)
            c.assert_not_called()
    def test_cutoff_must_not_move(self):
        with patch('research.sparse_auto.code_parity'),patch('research.sparse_auto.collect',return_value={}),patch('research.sparse_auto.predict',return_value={'cutoff':T+3600}):
            with self.assertRaises(ValueError):capture(T,T+120)
if __name__=='__main__':unittest.main()
