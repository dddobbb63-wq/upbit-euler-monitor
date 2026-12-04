import unittest
from research.sparse_tape import concentration,sparse_reconcile,verify
from surge.cross_venue import Bar

T=36000
def tick(t,v,side='BID'):
    return {'t':t*1000,'price':100.,'volume':v,'side':side}
class SparseTapeTests(unittest.TestCase):
    def test_empty_slot_requires_no_ticks(self):
        rows=[tick(T+1,10)]
        bars={T:Bar(T,100,100,100,100,10,1000)}
        self.assertTrue(sparse_reconcile(rows,bars,T,T+600))
        self.assertFalse(sparse_reconcile(rows+[tick(T+301,1)],bars,T,T+600))
        self.assertFalse(sparse_reconcile(rows,{T:Bar(T,100,100,100,100,11,1100)},T,T+600))
    def test_concentrated(self):
        r=concentration([tick(T+1,90),tick(T+61,5),tick(T+121,5)],T+300)
        self.assertEqual(r['status'],'concentrated')
        self.assertAlmostEqual(r['largest_share'],.9)
        self.assertEqual(r['buy_minutes'],3)
    def test_distributed(self):
        r=concentration([tick(T+1,10),tick(T+61,10),tick(T+121,10)],T+300)
        self.assertEqual(r['status'],'distributed')
        self.assertEqual(r['positive_cvd_minutes'],3)
    def test_zero_buy_and_unknown(self):
        self.assertIsNone(concentration([tick(T+1,10,'ASK')],T+300)['largest_share'])
        self.assertIsNone(verify({'status':'venue_halted'}, {},'A',T,T+100)['confirmation'])
    def test_mixed_and_window_bounds(self):
        r=concentration([tick(T-1,1000),tick(T+1,10),tick(T+61,10),tick(T+300,1000)],T+300)
        self.assertEqual(r['status'],'mixed')
        self.assertEqual(r['largest_share'],.5)
if __name__=='__main__':unittest.main()
