import json
import sqlite3
import unittest

from surge.lead_profile import percentile, summarize

TARGET='4h_5pct'
DAY=86400
HOUR=3600


class LeadProfileTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript("""
          CREATE TABLE observations (market TEXT,as_of INTEGER,published REAL,available REAL,reference TEXT,features TEXT,PRIMARY KEY(market,as_of));
          CREATE TABLE events (market TEXT,target TEXT,event_id INTEGER,first_hit_end INTEGER,PRIMARY KEY(market,target,event_id));
          CREATE TABLE event_leads (market TEXT,target TEXT,event_id INTEGER,lead_hours INTEGER,observation_as_of INTEGER,actual_lead_seconds REAL,PRIMARY KEY(market,target,event_id,lead_hours));
        """)

    def tearDown(self):
        self.db.close()

    def observe(self,t,market,score,eligible=True,reference='commit',published=None):
        pub=t if published is None else published
        self.db.execute('INSERT INTO observations VALUES (?,?,?,?,?,?)',
                        (market,t,pub,t,reference,json.dumps({'score':score,'signal_eligible':eligible})))

    def event(self,t,event_id,market='KRW-A',hours=1,actual=None,missing=False):
        self.db.execute('INSERT INTO events VALUES (?,?,?,?)',
                        (market,TARGET,event_id,t+hours*HOUR+900))
        self.db.execute('INSERT INTO event_leads VALUES (?,?,?,?,?,?)',
                        (market,TARGET,event_id,hours,None if missing else t,
                         None if missing else hours*HOUR if actual is None else actual))

    def peers(self,t,reference='commit',n=5):
        for i in range(n):
            self.observe(t,'KRW-P'+str(i),i,reference=reference)

    def result(self,h=1):
        return summarize(self.db)[TARGET][str(h)]

    def test_ties_and_self_exclusion(self):
        self.assertAlmostEqual(percentile(2,[1,2,2,3,4,5]),.3)
        self.assertEqual(percentile(9,[0,1,2,3,4,9]),1)
        self.assertIsNone(percentile(2,[1,2,3]))
        self.assertIsNone(percentile(None,[0,1,2,3,4,5]))

    def test_small_sample_suppressed(self):
        self.observe(DAY,'KRW-A',9)
        self.peers(DAY)
        self.event(DAY,1)
        f=self.result()['features']['score']
        self.assertEqual(f['matched_events'],1)
        self.assertEqual(f['eligible_case_coverage'],1)
        self.assertIsNone(f['mean_daily_median_percentile'])

    def test_reference_and_publication_must_match(self):
        self.observe(DAY,'KRW-A',9)
        self.peers(DAY,reference='different')
        for i in range(5):
            self.observe(DAY,'KRW-L'+str(i),i,published=DAY+60)
        self.event(DAY,1)
        self.assertEqual(self.result()['features']['score']['matched_events'],0)

    def test_missing_ineligible_and_euler(self):
        self.observe(DAY,'KRW-A',9,eligible=False)
        self.observe(DAY,'KRW-EUL',9)
        self.event(DAY,1)
        self.event(DAY,2,missing=True)
        self.event(DAY,1,market='KRW-EUL')
        c=self.result()['counts']
        self.assertEqual(c,{'events':2,'snapshot_present':1,'eligible_cases':0})

    def test_wrong_lead_rejected(self):
        self.observe(DAY,'KRW-A',9)
        self.event(DAY,1,actual=HOUR-1)
        with self.assertRaises(ValueError):
            self.result()

    def test_absent_snapshot_rejected(self):
        self.observe(DAY,'KRW-B',9)
        self.event(DAY,1)
        with self.assertRaises(ValueError):
            self.result()

    def test_ready_and_equal_day_weight(self):
        event_id=0
        for d in range(1,31):
            for h in range(8 if d==1 else 4):
                t=d*DAY+h*HOUR
                self.observe(t,'KRW-A',-1 if d==1 else 9)
                self.peers(t)
                event_id+=1
                self.event(t,event_id)
        f=self.result()['features']['score']
        self.assertEqual(f['status'],'descriptive_only')
        self.assertEqual(f['event_days'],30)
        self.assertEqual(f['matched_events'],124)
        self.assertAlmostEqual(f['mean_daily_median_percentile'],29/30)

    def test_empty(self):
        result=self.result()
        self.assertEqual(result['counts']['events'],0)
        self.assertIsNone(result['features']['score']['eligible_case_coverage'])


if __name__=='__main__':
    unittest.main()
