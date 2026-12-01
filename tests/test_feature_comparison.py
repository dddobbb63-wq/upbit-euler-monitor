import json
import sqlite3
import unittest
from surge.feature_comparison import auc, compare, features

class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript("""
          CREATE TABLE observations (as_of INTEGER,market TEXT,features TEXT);
          CREATE TABLE labels (as_of INTEGER,market TEXT,target TEXT,status TEXT);
        """)

    def tearDown(self):
        self.db.close()

    def add(self,t,market,status,score,eligible=True,extra=None):
        payload={'signal_eligible':eligible,'score':score}
        payload.update(extra or {})
        self.db.execute('INSERT INTO observations VALUES (?,?,?)',(t,market,json.dumps(payload)))
        self.db.execute('INSERT INTO labels VALUES (?,?,?,?)',(t,market,'4h_5pct',status))

    def test_auc_ties_and_direction(self):
        self.assertEqual(auc([2,3],[1,2]),.875)
        self.assertEqual(auc([1],[2]),0)
        self.assertEqual(auc([2],[2]),.5)
        self.assertIsNone(auc([], [1]))

    def test_only_mature_eligible_controls(self):
        for m,s,e in [('KRW-A','positive',True),('KRW-B','negative',True),
                      ('KRW-C','pending',True),('KRW-D','unknown',True),
                      ('KRW-EUL','positive',True),('KRW-F','negative',False)]:
            self.add(0,m,s,55,e)
        result=compare(self.db,'4h_5pct')
        self.assertEqual(result['counts'],{'positive':1,'negative':1,'pending':1,'unknown':1,
                                           'excluded_ineligible_or_eul':2,'mixed_cohorts':1})
        self.assertIsNone(result['features']['score']['matched_auc'])

    def test_same_cohort_only(self):
        self.add(0,'KRW-A','positive',1)
        self.add(3600,'KRW-B','negative',100)
        f=compare(self.db,'4h_5pct')['features']['score']
        self.assertEqual(f['cohorts'],0)
        self.assertEqual(f['matched_positive'],0)

    def test_ready_report_equal_day_weight(self):
        for day in range(30):
            for hour in range(4 if day else 8):
                t=day*86400+hour*3600
                self.add(t,'KRW-A','positive',60 if day else 10)
                self.add(t,'KRW-B','negative',40)
        f=compare(self.db,'4h_5pct')['features']['score']
        self.assertEqual(f['status'],'descriptive_only')
        self.assertEqual(f['matched_days'],30)
        self.assertAlmostEqual(f['matched_auc'],29/30)
        self.assertAlmostEqual(f['matched_median_difference'],(29*20-30)/30)

    def test_missing_coverage_suppresses_metric(self):
        for day in range(30):
            for h in range(10):
                t=day*86400+h*3600
                self.add(t,'KRW-A','positive',60 if h<5 else None)
                self.add(t,'KRW-B','negative',40)
        f=compare(self.db,'4h_5pct')['features']['score']
        self.assertEqual(f['positive_coverage'],.5)
        self.assertIsNone(f['matched_auc'])

    def test_normalization_and_bad_quality(self):
        row={'research_features':{'frames':{'h1':{'atr':2,'close':100,'vwap20':80,'macd_hist':1,'rsi':44},
                                               'h4':{'rsi':70}},
                                  'quality':{'h1':{'contiguous':41},'h4':{'contiguous':99,'api_error':'timeout'}},
                                  'trade_flow':{'status':'missing','buy_value_share':.9}}}
        f=features(row)
        self.assertEqual(f['h1.atr_pct'],.02)
        self.assertEqual(f['h1.vwap_gap'],.25)
        self.assertEqual(f['h1.macd_pct'],.01)
        self.assertIsNone(f['h4.rsi'])
        self.assertIsNone(f['buy_value_share'])
        self.assertIsNone(f['cvd_to_turnover'])
        self.assertIsNone(features({})['h1.rsi'])

if __name__=='__main__':
    unittest.main()
