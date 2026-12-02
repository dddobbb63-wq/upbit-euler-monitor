import sqlite3
import unittest
from surge.market import iso
from surge.reversal_fusion import diagnose, daily_context, last_trade, run, DAY

T=DAY*40*1000
NOW=T+25*60*1000

def row():
    return {'market':'KRW-UP2','as_of_utc':iso(T//1000),'available_at_utc':iso(T//1000+600),
            'score':46.53,'signal_eligible':False,'trade_warning':False,'market_alerts':[],
            'aggregate_mismatches':[],'data_quality':{'day':{'contiguous':31},'h1':{'contiguous':25}},
            'filters':{'liquidity':'pass','chase':'pass','reliability':'insufficient','long_trend':'downtrend'},
            'timeframes':{'h1':{'return_1':.01}},'last_24h_closed_return':-.02,'last_closed_price':50}

def daily():
    return {'return_30d':-.338,'return_7d':-.1672,'return_3d':-.0694,'day_end_ms':T}

def window(n):
    return {'status':'observed_unreconciled','value_krw':2000000*n,
            'buy_value_share':.65,'cvd_krw':600000*n,'trade_count':10*n,
            'value_growth':.6,'growth_acceleration':.2}

def tape():
    return {'market':'KRW-UP2','windows':{str(n):window(n) for n in (1,3,5)}}

class FusionTests(unittest.TestCase):
    def test_independent_watch_not_promotion(self):
        r=diagnose(row(),daily(),tape(),50.5,NOW)
        self.assertEqual(r['status'],'early_research_watch')
        self.assertFalse(r['original_eligible'])
        self.assertTrue(r['research_only'])

    def test_missing_or_negative_pressure(self):
        x=tape();del x['windows']['3']
        self.assertEqual(diagnose(row(),daily(),x,50.5,NOW)['status'],'setup_only')
        x=tape();x['windows']['3']['growth_acceleration']=-.1
        self.assertEqual(diagnose(row(),daily(),x,50.5,NOW)['status'],'setup_only')
        x=tape();x['windows']['3']['cvd_krw']=0
        self.assertIsNone(diagnose(row(),daily(),x,50.5,NOW)['pressure']['3'])

    def test_late_or_downside(self):
        self.assertEqual(diagnose(row(),daily(),tape(),53,NOW)['status'],'late_confirmation')
        self.assertEqual(diagnose(row(),daily(),tape(),47,NOW)['status'],'risk_blocked')
        self.assertEqual(diagnose(row(),daily(),tape(),None,NOW)['status'],'timing_unknown')

    def test_warning_and_liquidity(self):
        r=row();r['trade_warning']=True
        self.assertEqual(diagnose(r,daily(),tape(),50,NOW)['status'],'blocked')
        r=row();r['filters']['liquidity']='low'
        self.assertEqual(diagnose(r,daily(),tape(),50,NOW)['status'],'risk_blocked')

    def test_stale_future_and_missing_daily(self):
        self.assertEqual(diagnose(row(),daily(),tape(),50,T+76*60000)['status'],'blocked')
        self.assertEqual(diagnose(row(),daily(),tape(),50,T+500000)['status'],'blocked')
        self.assertEqual(diagnose(row(),None,tape(),50,NOW)['status'],'insufficient')
        d=daily();d['return_7d']=0
        self.assertEqual(diagnose(row(),d,tape(),50,NOW)['status'],'not_drawdown_setup')

    def test_book_is_optional_and_fresh(self):
        b={'mode':'orderbook_research_only','decision_at_ms':NOW-1000,
           'rows':[{'market':'KRW-UP2','status':'observed_unreconciled','age_ms':100,
                    'depth':{'imbalance':.3,'spread_bps':50}}]}
        r=diagnose(row(),daily(),tape(),50,NOW,b)
        self.assertTrue(r['book_context']['corroborates'])
        b['decision_at_ms']=NOW+1
        self.assertIsNone(diagnose(row(),daily(),tape(),50,NOW,b)['book_context'])

    def test_daily_history_excludes_open_and_future(self):
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE candles(market,frame,t,c)')
            end=T//1000
            for i in range(32):
                db.execute('INSERT INTO candles VALUES(?,?,?,?)',('KRW-UP2','day',end-(31-i)*DAY,100-i))
            d=daily_context(db,'KRW-UP2',T)
            self.assertAlmostEqual(d['return_30d'],-.30)
            db.execute('DELETE FROM candles WHERE t=?',(end-DAY,))
            self.assertIsNone(daily_context(db,'KRW-UP2',T))

    def test_trade_known_at_decision(self):
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE trades(market,sid,ts,received,price,session)')
            db.executemany('INSERT INTO trades VALUES(?,?,?,?,?,?)',[
                ('KRW-UP2',1,NOW-100,NOW-50,50,'s'),
                ('KRW-UP2',2,NOW-10,NOW+10,99,'s'),
                ('KRW-UP2',3,NOW-10,NOW,99,'other')])
            c={'decision_at_ms':NOW,'session':'s'}
            self.assertEqual(last_trade(db,'KRW-UP2',c),50)
            c['decision_at_ms']+=20000
            self.assertIsNone(last_trade(db,'KRW-UP2',c))

    def test_capture_stale_and_duplicates(self):
        c={'mode':'research_only','status':'observed_unreconciled','decision_at_ms':NOW,
           'closed_end_ms':NOW-180000,'session':'s','rows':[]}
        with self.assertRaises(ValueError):run([],None,None,c)
        c['closed_end_ms']=NOW-60000
        with self.assertRaises(ValueError):run([row(),row()],None,None,c)

if __name__=='__main__':
    unittest.main()
