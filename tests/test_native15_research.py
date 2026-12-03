import unittest
from surge.cross_venue import Bar
from surge.native15_research import reconcile,features15,candidate,PARENT,N

def sample():
    parents={};children={}
    for i in range(N):
        t=i*PARENT
        o=100 if i<6 else 100+(i-6)*.3
        c=o if i<6 else o+.3
        b=Bar(t,o,max(o,c)+.05,min(o,c)-.05,c,10 if i<6 else 30,1e6 if i<6 else 4e6)
        parents[t]=b
        # One actual child contains the observed activity; other slots absent.
        children[t+300]=Bar(t+300,b.o,b.h,b.l,b.c,b.v,b.q)
    return parents,children
class Native15Tests(unittest.TestCase):
    def test_sparse_children_reconcile_without_fill(self):
        p,c=sample()
        f=features15(p,c,N*PARENT)
        self.assertIsNotNone(f)
        self.assertEqual(f['relative_turnover'],4)
        self.assertTrue(candidate(f))
        self.assertEqual(len(c),8)
    def test_missing_parent_or_child(self):
        p,c=sample()
        del p[0]
        self.assertIsNone(features15(p,c,N*PARENT))
        p,c=sample()
        del c[300]
        self.assertIsNone(features15(p,c,N*PARENT))
    def test_aggregate_mismatch(self):
        p,c=sample();b=c[300]
        for bad in [Bar(b.t,b.o,b.h,b.l,b.c,b.v+1,b.q),
                    Bar(b.t,b.o,b.h,b.l,b.c,b.v,b.q+100),
                    Bar(b.t,b.o,b.h+1,b.l,b.c,b.v,b.q)]:
            c[300]=bad
            self.assertIsNone(features15(p,c,N*PARENT))
        self.assertFalse(reconcile(p[0],[b,b]))
    def test_future_not_used(self):
        p,c=sample()
        f=features15(p,c,N*PARENT)
        c[N*PARENT]=Bar(N*PARENT,100,200,99,150,1000,1e9)
        self.assertEqual(features15(p,c,N*PARENT),f)
    def test_no_chasing(self):
        p,c=sample();f=features15(p,c,N*PARENT)
        f['recent_return']=.04
        self.assertFalse(candidate(f))
if __name__=='__main__':unittest.main()
