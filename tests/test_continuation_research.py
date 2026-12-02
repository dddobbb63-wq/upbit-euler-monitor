import sqlite3
import unittest
from dataclasses import replace

from surge.market import Candle, iso
from surge.continuation_research import diagnose, load_bars, run, STEP

END=36000
DECISION=END+300
M='KRW-UP2'

def row():
    return {'market':M,'as_of_utc':iso(END),'available_at_utc':iso(END+120),
            'trade_warning':False,'market_alerts':[],'aggregate_mismatches':[],
            'data_quality':{'m5':{}},'filters':{'liquidity':'pass','chase':'already_moved'},
            'score':40,'signal_eligible':False}

def candles():
    price=[(100,103,99,102),(102,106,101,105),(105,108,104,107),(107,110,106,109),
           (109,109.5,107,108),(108,108.5,106.5,107),(107,108,106,107),
           (107,107.5,106.5,107),(107,108,106.5,107),
           (107,108,106.5,107.5),(107.5,109,107,108),(108,109,107.5,108.5)]
    return [Candle(END-(12-i)*STEP,o,h,l,c,10000,
                   4000000 if i<4 else 1500000 if i<9 else 3000000)
            for i,(o,h,l,c) in enumerate(price)]

class ContinuationTests(unittest.TestCase):
    def test_second_leg_independent_of_chase_gate(self):
        r=diagnose(row(),candles(),END,DECISION)
        self.assertEqual(r['status'],'second_leg_research_watch')
        self.assertAlmostEqual(r['retracement'],.4)
        self.assertFalse(r['original_eligible'])
        self.assertTrue(r['research_only'])

    def test_missing_and_future_candles_not_used(self):
        b=candles()
        self.assertEqual(diagnose(row(),b[:-1],END,DECISION)['status'],'insufficient')
        b[-1]=replace(b[-1],t=END)
        self.assertEqual(diagnose(row(),b,END,DECISION)['status'],'insufficient')

    def test_late_breakout(self):
        b=candles();b[-1]=replace(b[-1],high=114,close=113)
        self.assertEqual(diagnose(row(),b,END,DECISION)['status'],'late_confirmation')

    def test_support_failure(self):
        b=candles();b[-1]=replace(b[-1],low=105)
        self.assertEqual(diagnose(row(),b,END,DECISION)['status'],'distribution_risk')

    def test_heavy_pullback_and_weak_recovery(self):
        b=candles()
        for i in range(4,9):b[i]=replace(b[i],value=5000000)
        self.assertEqual(diagnose(row(),b,END,DECISION)['status'],'distribution_risk')
        b=candles()
        for i in range(9,12):b[i]=replace(b[i],value=1500000)
        self.assertEqual(diagnose(row(),b,END,DECISION)['status'],'pullback_watch')

    def test_liquidity_warning_and_time(self):
        r=row();r['trade_warning']=True
        self.assertEqual(diagnose(r,candles(),END,DECISION)['status'],'risk_blocked')
        r=row();r['filters']['liquidity']='low'
        self.assertEqual(diagnose(r,candles(),END,DECISION)['status'],'risk_blocked')
        self.assertEqual(diagnose(row(),candles(),END,END+60)['status'],'blocked')
        self.assertEqual(diagnose(row(),candles(),END,END+4501)['status'],'blocked')

    def test_archive_coverage_and_no_future(self):
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE coverage(market,frame,start,end)')
            db.execute('CREATE TABLE candles(market,frame,t,o,h,l,c,v,q)')
            self.assertIsNone(load_bars(db,M,END))
            db.execute('INSERT INTO coverage VALUES(?,?,?,?)',(M,'m5',END-3600,END+300))
            b=candles()
            db.executemany('INSERT INTO candles VALUES(?,?,?,?,?,?,?,?,?)',
                [(M,'m5',x.t,x.open,x.high,x.low,x.close,x.volume,x.value) for x in b+[replace(b[-1],t=END)]])
            self.assertEqual(len(load_bars(db,M,END)),12)
            self.assertEqual(run([row()],db,DECISION)['counts'],{'second_leg_research_watch':1})
            with self.assertRaises(ValueError):run([row(),row()],db,DECISION)

if __name__=='__main__':
    unittest.main()
