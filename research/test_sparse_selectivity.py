import unittest
from research.sparse_selectivity import describe,screens,summarize_split,FIELDS,ARMS
from research.sparse_label_audit import summarize
from research.test_sparse_event_replay import fixture,T

class SparseSelectivityTests(unittest.TestCase):
    def test_observed_gaps_and_turnover(self):
        raw,p,good=fixture((4,8,13,18,21))
        f=describe(raw,p,good,T)
        self.assertEqual(f['observed_slots'],19)
        self.assertEqual(f['recent_slots'],2)
        self.assertEqual(f['max_gap_slots'],1)
        self.assertEqual(f['recent_min_to_base_median'],3)
        self.assertEqual(f['recent_concentration'],.5)
    def test_dense_not_sparse(self):
        raw,p,good=fixture()
        with self.assertRaises(ValueError):describe(raw,p,good,T)
    def test_screen_boundaries(self):
        f={'recent_min_to_base_median':1.5,'recent_concentration':.75,'recent_return':.005,
           'close_vs_base_high':-.01,'close_location':.6,'observed_slots':18,'max_gap_slots':3}
        self.assertTrue(all(screens(f).values()))
        f['recent_concentration']=.751
        self.assertFalse(screens(f)['persistence'])
        self.assertFalse(screens(f)['joint'])
        self.assertTrue(screens(f)['response'])
        f['max_gap_slots']=4
        self.assertFalse(screens(f)['coverage'])
    def test_unknown_and_rejection_not_erased(self):
        vals=[{'positive':True,'net_return':.04,'status':'hit'},
              {'positive':False,'net_return':None,'status':'no_hit_exit_missing'},
              {'positive':None,'net_return':None,'status':'entry_missing'}]
        rows=[{'features':dict.fromkeys(FIELDS,i+1),'outcome':v,
               'screens':{k:k=='original' or i==0 for k in ARMS}} for i,v in enumerate(vals)]
        s=summarize_split(rows,summarize(vals))
        self.assertEqual(s['arms']['joint']['retained']['positive'],1)
        self.assertEqual(s['arms']['joint']['rejected']['negative'],1)
        self.assertEqual(s['arms']['joint']['rejected']['unknown'],1)
        self.assertEqual(s['feature_groups']['unknown']['count'],1)
        self.assertTrue(s['baseline_parity'])
if __name__=='__main__':unittest.main()
