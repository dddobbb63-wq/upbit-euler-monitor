import json
import sqlite3
import unittest
from surge.replay_regime import classify,context,HOUR

class ReplayRegimeTests(unittest.TestCase):
    def test_fixed_regimes(self):
        self.assertEqual(classify(.02,.75,12,12),'risk_on')
        self.assertEqual(classify(-.02,.25,12,12),'risk_off')
        self.assertEqual(classify(.001,.5,12,12),'quiet')
        self.assertEqual(classify(.02,.3,12,12),'mixed')
        self.assertEqual(classify(.02,.75,8,12),'unknown')
        self.assertEqual(classify(None,.75,12,12),'unknown')
    def test_closed_btc_and_all_cohort_breadth(self):
        db=sqlite3.connect(':memory:');candles=sqlite3.connect(':memory:')
        try:
            db.executescript('CREATE TABLE metadata(key,value);CREATE TABLE replay_samples(as_of,market,features,candle_eligible);')
            candles.executescript('CREATE TABLE candles(market,frame,t,c);CREATE TABLE coverage(market,frame,start,end);')
            t=25*HOUR
            names=['KRW-'+str(i) for i in range(12)]
            db.execute('INSERT INTO metadata VALUES (?,?)',('markets',json.dumps(names)))
            db.executemany('INSERT INTO replay_samples VALUES (?,?,?,?)',[(t,m,json.dumps({'h1.return_1':.01 if i<9 else -.01}),0) for i,m in enumerate(names)])
            candles.executemany("INSERT INTO candles VALUES ('KRW-BTC','h1',?,?)",[(i*HOUR,100+i) for i in range(26)])
            candles.execute("INSERT INTO coverage VALUES ('KRW-BTC','h1',0,?)",(26*HOUR,))
            a=context(db,candles,t,t+HOUR)[t]
            self.assertAlmostEqual(a['btc_4h_return'],124/120-1)
            self.assertAlmostEqual(a['btc_24h_return'],.24)
            self.assertEqual(a['sample_breadth'],.75)
            self.assertEqual(a['regime'],'risk_on')
            candles.execute("UPDATE candles SET c=1e9 WHERE t=?",(t,))
            self.assertEqual(context(db,candles,t,t+HOUR)[t],a)
            candles.execute("DELETE FROM candles WHERE t=?",(t-HOUR,))
            self.assertEqual(context(db,candles,t,t+HOUR)[t]['regime'],'unknown')
            db.execute('DELETE FROM replay_samples WHERE market=?',(names[0],))
            with self.assertRaises(ValueError):context(db,candles,t,t+HOUR)
        finally:db.close();candles.close()
