import json
import sqlite3
import unittest
from surge.replay_patterns import audit,DAY,HOUR,FEATURES,MODE
from surge.backtest import REPLAY_DELAY,first_open_after

class ReplayPatternsTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript('CREATE TABLE metadata(key,value); CREATE TABLE replay_samples(as_of,market,simulated_decision,candle_eligible,baseline,features); CREATE TABLE replay_outcomes(as_of,market,target,status,entry,exit,net_return);')
        self.db.executemany('INSERT INTO metadata VALUES (?,?)',[(k,json.dumps(v)) for k,v in {'schema_version':1,'mode':MODE,'start':0,'end':90*DAY}.items()])
    def tearDown(self):self.db.close()
    def add(self,t,m,status,value=1,eligible=1):
        pub=t+REPLAY_DELAY
        entry=first_open_after(pub)
        self.db.execute('INSERT INTO replay_samples VALUES (?,?,?,?,?,?)',(t,m,pub,eligible,50,json.dumps(dict.fromkeys(FEATURES,value))))
        self.db.execute('INSERT INTO replay_outcomes VALUES (?,?,?,?,?,?,?)',(t,m,'4h_5pct',status,entry,entry+900,.01))
    def test_reserved_and_purge_not_read(self):
        self.add(DAY,'KRW-A','positive')
        self.add(DAY,'KRW-B','negative')
        self.add(44*DAY,'KRW-A','invalid')
        self.add(45*DAY,'KRW-A','invalid')
        self.add(2*DAY,'KRW-A','unknown')
        r=audit(self.db,'4h_5pct',45*DAY)
        self.assertEqual(r['counts'],{'positive':1,'negative':1,'unknown':1})
        self.assertEqual(r['positive_episode_count'],1)
        self.assertIsNone(r['features']['risk_penalty']['matched_auc'])
    def test_matched_support(self):
        for d in range(30):
            for h in (0,5,10,15):
                t=d*DAY+h*HOUR
                self.add(t,'KRW-A','positive',2)
                self.add(t,'KRW-B','negative',1)
        r=audit(self.db,'4h_5pct',45*DAY)
        self.assertEqual(r['positive_episode_count'],120)
        self.assertEqual(r['features']['risk_penalty']['matched_auc'],1.)
        self.assertEqual(r['features']['risk_penalty']['mixed_cohorts'],120)
    def test_unknown_not_negative_and_ineligible_excluded(self):
        self.add(DAY,'KRW-A','unknown')
        self.add(DAY,'KRW-B','negative',eligible=0)
        r=audit(self.db,'4h_5pct',45*DAY)
        self.assertEqual(r['counts'],{'unknown':1})
        self.assertEqual(r['known_days'],0)
    def test_invalid_source_and_cutoff(self):
        with self.assertRaises(ValueError):audit(self.db,'4h_5pct',45*DAY+1)
        with self.assertRaises(ValueError):audit(self.db,'4h_net_up',45*DAY)
        self.db.execute("UPDATE metadata SET value=? WHERE key='mode'",(json.dumps('ml_research_only'),))
        with self.assertRaises(ValueError):audit(self.db,'4h_5pct',45*DAY)

if __name__=='__main__':unittest.main()
