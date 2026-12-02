"""End-to-end contract tests; synthetic data only, no prediction performance claim."""
import sqlite3
import unittest

from surge.market import iso
from surge.realtime_trades import Tape, report, MINUTE
from surge.realtime_reconcile import reconcile
from surge.orderbook_research import Tracker, parse_book
from surge.reversal_fusion import run, DAY

M='KRW-UP2'
T=40*DAY*1000
FIRST=T+10*MINUTE
END=FIRST+9*MINUTE
DECISION=END+10000
VALUES=[1000000,1000000,1000000,2000000,2000000,2000000,3000000,5000000,10000000]


class Client:
    def __init__(self,missing=False):
        self.missing=missing
    def get(self,path,**kw):
        assert path=='candles/minutes/1'
        assert kw['market']==M
        assert kw['to']==iso(END//1000)
        rows=[]
        for i,value in reversed(list(enumerate(VALUES))):
            if self.missing and i==8:continue
            t=FIRST+i*MINUTE
            rows.append(dict(market=M,candle_date_time_utc=iso(t//1000),
                opening_price=50,high_price=50,low_price=50,trade_price=50,
                candle_acc_trade_volume=value/50,candle_acc_trade_price=value))
        return rows


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tape=Tape(':memory:')
        self.history=sqlite3.connect(':memory:')
        self.history.execute('CREATE TABLE candles(market,frame,t,c)')
        # Three monotonically decreasing return horizons; no future bars.
        for i in range(31):
            self.history.execute('INSERT INTO candles VALUES(?,?,?,?)',
                (M,'day',T//1000-(31-i)*DAY,100-i))
        sid=0
        for i,value in enumerate(VALUES):
            for j,side in enumerate(('BID','BID','BID','ASK')):
                sid+=1;t=FIRST+i*MINUTE+j+1
                self.tape.add((M,sid,t,t+1,50,value/200,side),'session')
        self.snapshot=[dict(market=M,as_of_utc=iso(T//1000),
            available_at_utc=iso(T//1000+300),score=40,signal_eligible=False,
            trade_warning=False,market_alerts=[],aggregate_mismatches=[],
            data_quality={'day':{'contiguous':31},'h1':{'contiguous':25}},
            filters={'liquidity':'pass','reliability':'pass','long_trend':'downtrend','chase':'pass'},
            timeframes={'h1':{'return_1':.01}},last_24h_closed_return=-.02,last_closed_price=50)]
        self.capture=report(self.tape,{M},'session',FIRST,END+1,DECISION)

    def tearDown(self):
        self.tape.close()
        self.history.close()

    def book(self):
        t=DECISION-1000
        tracker=Tracker({M})
        tracker.book(parse_book(dict(type='orderbook',code=M,stream_type='REALTIME',
            level=0,timestamp=t,orderbook_units=[
            dict(ask_price=50.1+i*.1,bid_price=50-i*.1,ask_size=10,bid_size=30)
            for i in range(5)]),{M},t+1))
        return {'mode':'orderbook_research_only','decision_at_ms':t+1,
                'rows':tracker.report(t+1)}

    def test_full_pipeline_and_no_promotion(self):
        # Last fresh trade for price context, outside the closed-minute window.
        self.tape.add((M,999,END+1,END+2,50,1,'BID'),'session')
        # Real fusion thresholds need >=3 trades/min and simultaneous 1m/3m pressure.
        diagnostic=run(self.snapshot,self.history,self.tape.db,self.capture,self.book())
        r=diagnostic['rows'][0]
        # 30/7/3d changes are -30%, -9.09%, -4.11% in this fixture.
        self.assertEqual(r['status'],'early_research_watch')
        self.assertTrue(r['book_context']['corroborates'])
        self.assertFalse(r['original_eligible'])
        checked=reconcile(Client(),self.tape.db,self.capture,1)['rows'][0]
        self.assertEqual(checked['counts'],{'aggregate_match':9})
        self.assertEqual(checked['windows']['3']['status'],'aggregate_matched_research')
        self.assertEqual(diagnostic['mode'],'oversold_rebound_research_only')

    def test_post_capture_mismatch_does_not_become_signal(self):
        r=reconcile(Client(missing=True),self.tape.db,self.capture,1)['rows'][0]
        self.assertEqual(r['counts']['unexpected_ws_trade'],1)
        self.assertEqual(r['windows']['1']['status'],'insufficient_observed_windows')

    def test_missing_fast_data_is_not_zero(self):
        self.tape.db.execute('DELETE FROM trades WHERE ts>=? AND ts<?',(END-MINUTE,END))
        self.tape.add((M,999,END+1,END+2,50,1,'BID'),'session')
        capture=report(self.tape,{M},'session',FIRST,END+1,DECISION)
        r=run(self.snapshot,self.history,self.tape.db,capture)['rows'][0]
        self.assertEqual(r['status'],'setup_only')
        self.assertIsNone(r['pressure']['1'])

if __name__=='__main__':
    unittest.main()
