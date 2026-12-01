import json
import sqlite3
import unittest
from surge.ml_dataset import fit_transform
from surge.ml_paired_validation import daily_pairs,analyze,quantile,report,DAY

class PairedTests(unittest.TestCase):
    def test_paired_unknown_shared_cancels(self):
        db=sqlite3.connect(':memory:')
        try:
            db.executescript('CREATE TABLE samples(as_of,market,published,reference,split,baseline,features); CREATE TABLE outcomes(as_of,market,status,label,entry,exit,net_return);')
            spec=fit_transform([{'score':10},{'score':20},{'score':30}])
            # Baseline picks A,B,C; model picks D,C,B. B is unknown and shared.
            for m,score,y in [('A',40,None),('B',30,None),('C',20,0),('D',10,1)]:
                db.execute('INSERT INTO samples VALUES (?,?,?,?,?,?,?)',(0,'KRW-'+m,60,'r','validation',score,json.dumps({'score':score})))
                db.execute('INSERT INTO outcomes VALUES (?,?,?,?,?,?,?)',(0,'KRW-'+m,'unknown' if y is None else 'positive' if y else 'negative',y,None,None,None if y is None else .01))
            d=daily_pairs(db,spec,{'weights':[-1.,0.],'intercept':0.})
            self.assertEqual(d[0],[0,1,3,1,0,3])
        finally:db.close()

    def test_paired_bootstrap_positive(self):
        d={i:[4,4,30,12,8,0] for i in range(42)}
        a=analyze(d,0,42*DAY)
        self.assertTrue(a['gate_pass'])
        self.assertEqual(a,analyze(d,0,42*DAY))
        self.assertAlmostEqual(a['bootstrap_interval'][0],4/30)

    def test_no_improvement(self):
        d={i:[-1,2,30,8,8,3] for i in range(42)}
        self.assertFalse(analyze(d,0,42*DAY)['gate_pass'])
        self.assertEqual(analyze(d,0,42*DAY)['status'],'validation_gate_not_passed')

    def test_insufficient_days_and_coverage(self):
        for d,end in [({i:[4,4,30,12,8,0] for i in range(41)},42*DAY),
                      ({i:[4,4,30,12,8,0] for i in range(42)},60*DAY),
                      ({i:[4,4,30,12,8,15] for i in range(42)},42*DAY)]:
            self.assertEqual(analyze(d,0,end)['status'],'insufficient_data')

    def test_empty(self):
        self.assertIsNone(analyze({},0,42*DAY)['paired_delta_bounds'])
        self.assertFalse(analyze({},0,42*DAY)['gate_pass'])

    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):analyze({},1,42*DAY)
        with self.assertRaises(ValueError):analyze({42:[0]*6},0,42*DAY)

    def test_quantile(self):
        self.assertEqual(quantile([0,10],.25),2.5)

if __name__=='__main__':unittest.main()
