import json
import sqlite3
import unittest
from surge.ml_logistic import sigmoid,predict,fit,ap,evaluate,train
from surge.ml_dataset import fit_transform

class LogisticTests(unittest.TestCase):
    def test_stable_sigmoid(self):
        self.assertEqual(sigmoid(1000),1.)
        self.assertEqual(sigmoid(-1000),0.)
        self.assertEqual(sigmoid(0),.5)
    def test_deterministic_learning(self):
        rows=[([-2.,0.],0),([2.,0.],1)]*100
        a=fit(rows,2)
        self.assertEqual(a,fit(rows,2))
        self.assertGreater(predict([2.,0.],a),.9)
        self.assertLess(predict([-2.,0.],a),.1)
    def test_invalid_matrix(self):
        for rows in ([],[([1.],1)],[([1.],0),([float('nan')],1)]):
            with self.assertRaises(ValueError):fit(rows,1)
    def test_average_precision_ties(self):
        self.assertAlmostEqual(ap([(1,1),(1,0),(0,1)]),7/12)
        self.assertIsNone(ap([(1,0)]))
    def db(self):
        db=sqlite3.connect(':memory:')
        db.executescript("""
            CREATE TABLE samples(as_of,market,published,reference,split,baseline,features);
            CREATE TABLE outcomes(as_of,market,status,label,entry,exit,net_return);
            CREATE TABLE metadata(key,value);
        """)
        return db
    def add(self,db,t,m,split,score,y):
        db.execute('INSERT INTO samples VALUES (?,?,?,?,?,?,?)',(t,m,t+60,'ref',split,score,json.dumps({'score':score})))
        status='unknown' if y is None else 'positive' if y else 'negative'
        db.execute('INSERT INTO outcomes VALUES (?,?,?,?,?,?,?)',(t,m,status,y,None,None,None if y is None else .05 if y else -.02))
    def test_matched_ranking_unknown(self):
        with self.db() as db:
            spec=fit_transform([{'score':20},{'score':40},{'score':60}])
            for i,(score,y) in enumerate([(80,None),(60,1),(40,0),(20,1)]):
                self.add(db,0,'KRW-'+str(i),'validation',score,y)
            r=evaluate(db,'validation',spec,{'weights':[-1.,0.],'intercept':0.})
            self.assertEqual(r['ranking']['baseline']['precision_at_3_bounds'],[1/3,2/3])
            self.assertEqual(r['ranking']['logistic']['precision_at_3_bounds'],[2/3,2/3])
            self.assertEqual(r['ranking']['random']['hits'],1.5)
            self.assertEqual(r['known_classification_rows'],3)
    def test_holdout_not_read_during_train(self):
        with self.db() as db:
            spec=fit_transform([{'score':20},{'score':80}])
            meta={'schema_version':1,'mode':'ml_research_only','target':'4h_5pct','status':'training_candidate',
                'transform':spec,'split_boundaries':{}}
            db.executemany('INSERT INTO metadata VALUES (?,?)',[(k,json.dumps(v)) for k,v in meta.items()])
            for d in range(30):
                for i in range(8):
                    self.add(db,d*86400,'KRW-'+str(i),'train',20 if i<4 else 80,int(i>=4))
            for i in range(4):
                self.add(db,31*86400,'KRW-'+str(i),'validation',20*i,int(i>=2))
            # Corrupt holdout deliberately; train must not read it.
            self.add(db,40*86400,'KRW-Z','holdout',20,1)
            db.execute("UPDATE outcomes SET label=999 WHERE market='KRW-Z'")
            result=train(db)
            self.assertEqual(result['status'],'frozen_research_candidate')
            self.assertEqual(result['validation']['cohorts'],1)
            with self.assertRaises(ValueError):evaluate(db,'holdout',spec,result['model'])
    def test_insufficient_training(self):
        with self.db() as db:
            meta={'schema_version':1,'mode':'ml_research_only','target':'4h_5pct',
                'status':'insufficient_training_data','transform':fit_transform([]),'split_boundaries':{}}
            db.executemany('INSERT INTO metadata VALUES (?,?)',[(k,json.dumps(v)) for k,v in meta.items()])
            self.assertEqual(train(db)['status'],'insufficient_training_data')
    def test_mixed_cohort_rejected(self):
        with self.db() as db:
            spec=fit_transform([{'score':20},{'score':40}])
            for i in range(3):self.add(db,0,'KRW-'+str(i),'validation',20,1)
            db.execute("UPDATE samples SET reference='other' WHERE market='KRW-0'")
            with self.assertRaises(ValueError):evaluate(db,'validation',spec,{'weights':[0.,0.],'intercept':0.})

if __name__=='__main__':unittest.main()
