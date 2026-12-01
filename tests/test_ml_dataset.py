import json
import sqlite3
import unittest

from surge.ml_dataset import prepare, partition, fit_transform, transform, FEATURES, DAY

class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.src=sqlite3.connect(':memory:')
        self.dst=sqlite3.connect(':memory:')
        self.src.executescript("""
        CREATE TABLE observations(as_of,market,published,available,reference,features);
        CREATE TABLE labels(market,as_of,target,status,entry,exit,net_return);
        CREATE TABLE metadata(key,value);
        """)
        self.src.executemany('INSERT INTO metadata VALUES (?,?)',[(k,json.dumps(v)) for k,v in
           {'schema_version':1,'mode':'research_only_confirmed_git_push','start':0,'end':60*DAY}.items()])
    def tearDown(self):
        self.src.close();self.dst.close()
    def add(self,t,m='KRW-A',score=50,status='positive',eligible=True,ref='abc'):
        pub=t+60
        self.src.execute('INSERT INTO observations VALUES (?,?,?,?,?,?)',
          (t,m,pub,t,ref,json.dumps({'score':score,'signal_eligible':eligible,'risk_penalty':0})))
        if status:
            known=status in ('positive','negative')
            self.src.execute('INSERT INTO labels VALUES (?,?,?,?,?,?,?)',
              (m,t,'4h_5pct',status,t+900,t+1800 if known else None,.04 if known else None))
    def prepare(self):
        return prepare(self.src,self.dst,'4h_5pct',0,40*DAY,50*DAY,60*DAY)
    def test_purge(self):
        self.assertEqual(partition(39*DAY,0,40*DAY,50*DAY,60*DAY),'train')
        self.assertEqual(partition(39*DAY+1,0,40*DAY,50*DAY,60*DAY),'purged')
        self.assertEqual(partition(40*DAY,0,40*DAY,50*DAY,60*DAY),'validation')
        self.assertEqual(partition(59*DAY+1,0,40*DAY,50*DAY,60*DAY),'purged')
    def test_fit_only_train_known(self):
        self.add(DAY,score=20)
        self.add(2*DAY,score=40,status='negative')
        self.add(3*DAY,score=100,status='unknown')
        self.add(41*DAY,score=100)
        self.add(51*DAY,score=0,status='pending')
        r=self.prepare()
        self.assertEqual(r['transform']['features']['score']['median'],30)
        self.assertEqual(r['transform']['train_rows'],2)
        self.assertEqual(r['counts']['holdout']['pending'],1)
        self.assertEqual(r['status'],'insufficient_training_data')
        self.assertIsNone(self.dst.execute("SELECT label FROM outcomes WHERE status='unknown'").fetchone()[0])
    def test_exclusions_and_separated_labels(self):
        self.add(DAY)
        self.add(DAY,'KRW-EUL')
        self.add(DAY,'KRW-BTC')
        self.add(DAY,'KRW-B',eligible=False)
        self.add(39*DAY)
        r=self.prepare()
        self.assertEqual(r['excluded']['ineligible_or_reference'],3)
        self.assertEqual(r['excluded']['purged'],1)
        raw=json.loads(self.dst.execute('SELECT features FROM samples').fetchone()[0])
        self.assertEqual(set(raw),set(FEATURES))
        self.assertNotIn('net_return',raw)
        self.assertNotIn('market',raw)
    def test_missing_and_clipping(self):
        spec=fit_transform([{'score':10},{'score':20},{'score':30}])
        self.assertEqual(spec['columns'],['score','score.missing'])
        self.assertEqual(transform({},spec),[0.,1])
        self.assertEqual(transform({'score':10000},spec),[20.,0])
        self.assertNotIn('risk_penalty',spec['features'])
    def test_mixed_reference_rejected(self):
        self.add(DAY)
        self.add(DAY,'KRW-B',ref='other')
        with self.assertRaises(ValueError):self.prepare()
    def test_future_outcome_rejected(self):
        self.add(DAY)
        self.src.execute('UPDATE labels SET exit=?',(2*DAY,))
        with self.assertRaises(ValueError):self.prepare()
    def test_missing_label_retained(self):
        self.add(DAY,status=None)
        r=self.prepare()
        self.assertEqual(r['counts']['train']['unknown'],1)
        self.assertEqual(r['transform']['train_rows'],0)
    def test_readiness_gate(self):
        for d in range(1,31):
            for i in range(8):
                self.add(d*DAY,'KRW-'+str(i),status='positive' if i<4 else 'negative')
        r=self.prepare()
        self.assertEqual(r['status'],'training_candidate')
        self.assertEqual(r['counts']['train']['positive'],120)
        self.assertEqual(r['known_outcome_days']['train'],30)

if __name__=='__main__':unittest.main()
