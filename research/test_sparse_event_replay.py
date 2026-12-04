import unittest
from math import fsum
from surge.market import Candle
from surge.prebreakout import features
from research.sparse_event_replay import parent_matches,sparse_features,evaluate_market
T=18000

def fixture(gaps=()):
    raw={}
    for i,t in enumerate(range(T-7200,T,300)):
        if i in gaps:continue
        o=100 if i<21 else 100+(i-21)*.2
        c=o if i<21 else o+.2
        raw[t]=Candle(t,o,max(o,c)+.1,min(o,c)-.1,c,1 if i<21 else 3,1e6 if i<21 else 3e6)
    parents={}
    for h in (T-7200,T-3600):
        rows=[b for t,b in raw.items() if h<=t<h+3600]
        if rows:
            parents[h]=Candle(h,rows[0].open,max(b.high for b in rows),min(b.low for b in rows),
                              rows[-1].close,fsum(b.volume for b in rows),fsum(b.value for b in rows))
    return raw,parents,set(parents)

class SparseEventTests(unittest.TestCase):
    def test_dense_feature_parity(self):
        raw,p,good=fixture()
        self.assertEqual(sparse_features(raw,p,good,T),('dense',features(list(raw.values()),T)))
    def test_sparse_does_not_fill_missing_prices(self):
        raw,p,good=fixture((4,8,13,18,21))
        state,f=sparse_features(raw,p,good,T)
        self.assertEqual(state,'sparse_ready')
        self.assertEqual(f['turnover'],2e6)
        self.assertEqual(f['up_closes'],2)
        self.assertAlmostEqual(f['relative_turnover'],2)
        self.assertEqual(len(raw),19)
    def test_inconsistent_parent_and_uncovered(self):
        raw,p,good=fixture((4,))
        h=T-7200
        b=p[h]
        p[h]=Candle(h,b.open,b.high,b.low,b.close,b.volume+1,b.value)
        self.assertEqual(sparse_features(raw,p,good,T),('unreconciled',None))
        raw,p,good=fixture((4,))
        self.assertEqual(sparse_features(raw,p,{h},T),('unreconciled',None))
        self.assertFalse(parent_matches(p[h],[]))
    def test_missing_final_and_early_anchor(self):
        for gaps in ((23,), (0,1,2), (12,13,14), tuple(range(3,18))):
            raw,p,good=fixture(gaps)
            self.assertEqual(sparse_features(raw,p,good,T),('insufficient_observed_support',None))
    def test_unknown_label_retained(self):
        raw,p,good=fixture((4,8,13,18,21))
        c,o,e=evaluate_market(raw,p,good,{},T-7200,T+14700)
        self.assertEqual(c['hourly_grid'],1)
        self.assertEqual(o['strict_hour'],[])
        self.assertEqual(o['sparse_only'],[None])
        self.assertEqual(o['strict_plus_sparse'],[None])
        self.assertEqual(e['known_events'],0)
        self.assertEqual(e['strategies']['sparse_only']['unknown_selected'],1)
if __name__=='__main__':unittest.main()
