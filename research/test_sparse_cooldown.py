import unittest
from research.sparse_cooldown import select,compare_sets
from research.sparse_selectivity import ARMS
H=3600
def flags(p=False,j=False):
    return {k:True if k=='original' else p if k=='persistence' else j if k=='joint' else False for k in ARMS}
class SparseCooldownTests(unittest.TestCase):
    def test_independent_cooldown_replacement(self):
        rows=[(2*H,flags()),(3*H,flags(True,True)),(7*H,flags(True,True)),(8*H,flags(True,True))]
        s=select(rows,0)
        self.assertEqual(s['original'],[2*H,7*H])
        self.assertEqual(s['persistence'],[3*H,8*H])
        self.assertEqual(s['joint'],[3*H,8*H])
    def test_exact_cooldown_not_four_hours(self):
        s=select([(2*H,flags(True)),(6*H,flags(True)),(7*H,flags(True))],0)
        self.assertEqual(s['persistence'],[2*H,7*H])
    def test_invalid_grid(self):
        for rows in ([(H,flags()),(H,flags())],[(H+1,flags())],[(2*H,flags()),(H,flags())]):
            with self.assertRaises(ValueError):select(rows,0)
    def test_displacement_and_unknown(self):
        outcomes={1:{'status':'hit','positive':True,'net_return':.04},2:{'status':'entry_missing','positive':None,'net_return':None},3:{'status':'no_hit','positive':False,'net_return':-.01}}
        x=compare_sets([1,3],[1],[2],outcomes)
        self.assertEqual(x['displaced_vs_postfilter']['positive'],1)
        self.assertEqual(x['new_vs_postfilter']['unknown'],1)
        self.assertEqual(x['removed_vs_original']['negative'],1)
        self.assertEqual(x['causal_reselection']['selected'],1)
        with self.assertRaises(ValueError):compare_sets([1],[2],[3],outcomes)
if __name__=='__main__':unittest.main()
