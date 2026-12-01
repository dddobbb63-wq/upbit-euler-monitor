import json
import sqlite3
import unittest
from surge.replay_ml import load,support,ready,fit_spec,vector,metrics,random_metrics,report,FEATURES,MODE,DAY
from surge.backtest import REPLAY_DELAY,first_open_after

def row(t,m,y,v=1):
    pub=t+REPLAY_DELAY
    entry=first_open_after(pub)
    return (t,m,pub,50,dict.fromkeys(FEATURES,v),y,entry,entry+900,.05 if y==1 else -.01 if y==0 else None)

class ReplayMLTests(unittest.TestCase):
    def test_training_spec_and_missing(self):
        a=row(0,'A',1,2);b=row(3600,'B',0,4);c=row(7200,'C',None,100)
        spec=fit_spec([a,b,c])
        self.assertEqual(spec[FEATURES[0]],(3,1))
        self.assertEqual(vector(row(0,'D',None,None),spec),[0.,1.]*len(spec))
    def test_class_coverage_not_hidden_by_imbalance(self):
        rows=[row(i*3600,'A',0,1) for i in range(10)]+[row(0,'B',1,None)]
        self.assertEqual(fit_spec(rows),{})
    def test_episode_recall(self):
        rows=[row(0,m,y) for m,y in [('A',1),('B',None),('C',0),('D',1)]]
        a=metrics(rows,[4,3,2,1])
        self.assertEqual(a['positive_episode_count'],2)
        self.assertEqual(a['detected_episode_count'],1)
        self.assertEqual(a['episode_recall'],.5)
    def test_support_gate(self):
        self.assertFalse(ready(support([row(0,'A',1)])))
        self.assertTrue(ready({'positive':100,'negative':100,'days':30,'episodes':30}))
    def test_same_budget_and_unknown(self):
        rows=[row(0,m,y) for m,y in [('A',1),('B',None),('C',0),('D',1)]]
        a=metrics(rows,[4,3,2,1])
        self.assertEqual(a['precision_bounds'],[1/3,2/3])
        self.assertEqual(a['recall_known_opportunities'],.5)
        self.assertEqual(a['false_positive_rate_known'],1.)
        self.assertEqual(random_metrics(rows)['expected_hits'],1.5)
    def test_sql_time_window(self):
        db=sqlite3.connect(':memory:')
        try:
            db.executescript('CREATE TABLE replay_samples(as_of,market,simulated_decision,baseline,features,candle_eligible); CREATE TABLE replay_outcomes(as_of,market,target,status,entry,exit,net_return);')
            for t in (0,DAY):
                r=row(t,'A',1)
                db.execute('INSERT INTO replay_samples VALUES (?,?,?,?,?,1)',(*r[:4],json.dumps(r[4])))
                db.execute('INSERT INTO replay_outcomes VALUES (?,?,?,?,?,?,?)',(t,'A','4h_5pct','positive' if t==0 else 'invalid',*r[6:]))
            self.assertEqual(len(load(db,'4h_5pct',0,DAY)),1)
            with self.assertRaises(ValueError):load(db,'4h_5pct',DAY,2*DAY)
        finally:db.close()
    def test_reject_non_replay(self):
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE metadata(key,value)')
            db.execute('INSERT INTO metadata VALUES (?,?)',('mode',json.dumps('ml_research_only')))
            with self.assertRaises(ValueError):report(db,'4h_5pct',40*DAY,50*DAY,70*DAY)
    def test_empty_metrics(self):
        self.assertIsNone(metrics([],[])['precision_bounds'])

if __name__=='__main__':unittest.main()
