import json
import sqlite3
import unittest
from surge.ml_readiness import audit,DAY

class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript('CREATE TABLE scores(as_of,market,payload); CREATE TABLE publications(as_of,published_at,source,reference);')
    def tearDown(self):self.db.close()
    def add(self,t,source='git_push',market='KRW-A',eligible=True,rich=True):
        from datetime import datetime,timezone
        stamp=datetime.fromtimestamp(t+60,timezone.utc).isoformat()
        self.db.execute('INSERT INTO publications VALUES (?,?,?,?)',(t,stamp,source,'ref'))
        self.db.execute('INSERT INTO scores VALUES (?,?,?)',(t,market,json.dumps({'market':market,'available_at_utc':stamp,'signal_eligible':eligible,'score':50,'research_features':{'last_24h_closed_return':.01} if rich else None})))
    def test_empty(self):
        r=audit(self.db,0,DAY)
        self.assertEqual(r['confirmed_cohorts'],0)
        self.assertIsNone(r['feature_coverage']['score'])
    def test_excludes_pr_and_reference(self):
        self.add(0,source='artifact')
        self.add(3600,market='KRW-BTC')
        self.add(7200)
        r=audit(self.db,0,DAY)
        self.assertEqual(r['confirmed_cohorts'],2)
        self.assertEqual(r['eligible_rows'],1)
        self.assertEqual(r['feature_coverage']['score'],1)
    def test_coverage(self):
        self.add(0,rich=False)
        self.add(3600)
        r=audit(self.db,0,DAY)
        self.assertEqual(r['rich_rows'],1)
        self.assertEqual(r['feature_coverage']['last_24h_closed_return'],.5)
        self.assertEqual(r['status'],'insufficient_rich_history')
    def test_thirty_days_not_training_ready(self):
        for d in range(30):self.add(d*DAY)
        self.assertEqual(audit(self.db,0,30*DAY)['status'],'label_audit_required')
