import unittest
from surge.market import Candle, iso
from surge.realtime_reconcile import compare_minutes, rest_bars, reconcile, observed_bars
from surge.realtime_trades import Tape, MINUTE

def bar(t, value=100):
    return Candle(t//1000, 10, 10, 10, 10, 10, value)

def obs(**kwargs):
    d=dict(low=10,high=10,volume=10,value=100,buy_value=70,count=3,buy_count=2,max_lag=10)
    d.update(kwargs)
    return d

def api_row(t):
    return dict(market='KRW-UP2',candle_date_time_utc=iso(t//1000),
                opening_price=10,high_price=10,low_price=10,trade_price=10,
                candle_acc_trade_volume=10,candle_acc_trade_price=100)

class ReconcileTests(unittest.TestCase):
    def test_distinguish_missing_and_no_trade(self):
        states,usable=compare_minutes({60000:obs()},{60000:bar(60000),120000:bar(120000)},True,60000,240000)
        self.assertEqual(states,{60000:'aggregate_match',120000:'missing_ws_trades',180000:'rest_no_trade'})
        self.assertEqual(set(usable),{60000})

    def test_unknown_page_and_conflict(self):
        states,usable=compare_minutes({60000:obs()},{},False,60000,180000)
        self.assertEqual(states,{60000:'unexpected_ws_trade',120000:'unknown_rest_coverage'})
        self.assertFalse(usable)

    def test_delay_and_mismatch(self):
        states,usable=compare_minutes({60000:obs(max_lag=6000),120000:obs(volume=9)},
                    {60000:bar(60000),120000:bar(120000)},True,60000,180000)
        self.assertEqual(states,{60000:'delayed_ws_trade',120000:'aggregate_mismatch'})
        self.assertFalse(usable)

    def test_rest_boundary_and_span(self):
        class Client:
            def get(self,path,**kw):
                self.args=(path,kw)
                return [api_row(120000),api_row(0)]
        c=Client()
        rows,spans=rest_bars(c,'KRW-UP2',60000,180000)
        self.assertEqual(set(rows),{120000})
        self.assertTrue(spans)
        self.assertEqual(c.args[1]['to'],iso(180))
        c.get=lambda *a,**k:[api_row(180000)]
        with self.assertRaises(ValueError):
            rest_bars(c,'KRW-UP2',60000,180000)

    def test_post_decision_and_session_excluded(self):
        tape=Tape(':memory:')
        try:
            tape.add(('KRW-UP2',1,60001,60002,10,10,'BID'),'s')
            tape.add(('KRW-UP2',2,60003,130000,10,10,'ASK'),'s')
            tape.add(('KRW-UP2',3,60005,60006,10,10,'ASK'),'other')
            a=observed_bars(tape.db,'KRW-UP2','s',60000,120000,125000)
            self.assertEqual(a[60000]['count'],1)
            self.assertEqual(a[60000]['buy_value'],100)
        finally:
            tape.close()

    def test_reconcile_budget_and_matched_windows(self):
        class Client:
            def get(self,*a,**k):
                return [api_row(t) for t in (180000,120000,60000,0)]
        tape=Tape(':memory:')
        try:
            for i in range(1,4):
                tape.add(('KRW-UP2',i,i*MINUTE+1,i*MINUTE+2,10,10,'BID'),'s')
            r={'mode':'research_only','closed_end_ms':240000,'decision_at_ms':250000,
               'first_received_ms':60000,'last_received_ms':245000,'session':'s',
               'rows':[{'market':'KRW-UP2','windows':{'1':{'status':'observed_unreconciled','growth_acceleration':2,'meets_research_value_floor':True}}},
                       {'market':'KRW-Z','windows':{}}]}
            out=reconcile(Client(),tape.db,r,1)
            self.assertEqual(out['unchecked_markets'],['KRW-Z'])
            self.assertEqual(out['rows'][0]['windows']['1']['status'],'aggregate_matched_research')
            self.assertEqual(out['rows'][0]['counts'],{'aggregate_match':3})
            self.assertEqual(out['rows'][0]['accumulation_research']['1']['status'],'aggregate_checked_research')
            self.assertEqual(out['rows'][0]['accumulation_research']['15']['status'],'unknown_window')
        finally:
            tape.close()

    def test_expansion_requires_bounded_deadline(self):
        r={'mode':'research_only','closed_end_ms':240000,'decision_at_ms':250000,
           'first_received_ms':60000,'last_received_ms':245000,'session':'s',
           'rows':[{'market':'KRW-UP2','windows':{}}]}
        for extra in ({},{'selection':['KRW-UP2']},{'selection':['KRW-UP2'],'deadline_ms':310001}):
            with self.assertRaises(ValueError):reconcile(None,None,r,48,**extra)
    def test_expansion_stops_new_requests_at_deadline(self):
        calls=[]
        class Client:
            def get(self,*a,**k):
                calls.append(k['market'])
                return [api_row(t) for t in (180000,120000,60000,0)]
        names=['KRW-UP2','KRW-Z']
        r={'mode':'research_only','closed_end_ms':240000,'decision_at_ms':250000,
           'first_received_ms':60000,'last_received_ms':245000,'session':'s',
           'rows':[{'market':m,'windows':{}} for m in names]}
        times=iter([250001,310000,310001])
        tape=Tape(':memory:')
        try:
            out=reconcile(Client(),tape.db,r,48,selection=names,deadline_ms=310000,clock_ms=lambda:next(times))
            self.assertEqual(calls,['KRW-UP2'])
            self.assertEqual(out['unchecked_markets'],['KRW-Z'])
            self.assertEqual(out['verification_stop_reason'],'start_deadline')
        finally:tape.close()
    def test_expansion_stops_on_api_block(self):
        from surge.market import Blocked
        calls=[]
        class Client:
            def get(self,*a,**k):
                calls.append(k['market']);raise Blocked('test')
        names=['KRW-UP2','KRW-Z']
        r={'mode':'research_only','closed_end_ms':240000,'decision_at_ms':250000,
           'first_received_ms':60000,'last_received_ms':245000,'session':'s',
           'rows':[{'market':m,'windows':{}} for m in names]}
        out=reconcile(Client(),None,r,48,selection=names,deadline_ms=310000,clock_ms=lambda:250001)
        self.assertEqual(calls,['KRW-UP2'])
        self.assertEqual(out['unchecked_markets'],['KRW-Z'])
        self.assertEqual(out['verification_stop_reason'],'api_blocked')

if __name__=='__main__':
    unittest.main()
