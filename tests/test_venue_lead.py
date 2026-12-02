import unittest
from unittest.mock import patch
from surge.cross_venue import Bar,STEP,fetch
from surge.venue_lead import compare,pearson

class LeadTests(unittest.TestCase):
    def test_bithumb_cutoff(self):
        with patch('surge.cross_venue.get',return_value=[]) as g:
            fetch('bithumb','BTC',0,3600)
            self.assertEqual(g.call_args.kwargs['to'],'1970-01-01T10:00:00')
    def test_direction_and_common_support(self):
        from random import Random
        r=Random(7)
        n=7*86400//STEP
        returns=[r.uniform(-.02,.02) for _ in range(n)]
        foreign={i*STEP:Bar(i*STEP,100,103,97,100*(1+x),1,None) for i,x in enumerate(returns)}
        up={i*STEP:Bar(i*STEP,100,103,97,100*(1+returns[i-2]),1,None) for i in range(2,n)}
        report=compare(up,foreign,0,n*STEP)
        for row in report.values():
            self.assertAlmostEqual(row['correlations']['2'],1)
            self.assertGreater(row['correlations']['2'],row['correlations']['0'])
        del up[100*STEP]
        after=compare(up,foreign,0,n*STEP)
        self.assertEqual(report['first_five_days']['common_pairs']-after['first_five_days']['common_pairs'],7)
    def test_small_constant(self):
        self.assertIsNone(pearson([1]*50,[2]*50))
        self.assertIsNone(pearson([1,2],[1,2]))
    def test_no_data(self):
        r=compare({}, {},0,7*86400)
        self.assertEqual(r['last_two_days']['common_pairs'],0)
        self.assertTrue(all(x is None for x in r['last_two_days']['correlations'].values()))
if __name__=='__main__':unittest.main()
