import json
import unittest
from unittest.mock import patch
from surge.realtime_trades import Tape,MINUTE
from surge.realtime_universe_joint import TapeSink,verification_plan,assemble
from surge.market import iso

class JointUniverseTests(unittest.TestCase):
    def setUp(self):
        self.tape=Tape(':memory:');self.markets={'KRW-A','KRW-B','KRW-C','KRW-D'}
        self.sink=TapeSink(self.markets,self.tape)
    def tearDown(self):self.tape.close()
    def put(self,m,sid,t):
        self.sink.write(json.dumps({'type':'trade','trade':[m,sid,t,t+1,10,10,'BID']}))
    def book(self,termination='duration_limit'):
        return {'mode':'orderbook_research_only','termination':termination,'decision_at_ms':250000,
                'event_count':sum(self.sink.trade.values())+sum(self.sink.book.values()),
                'rows':[{'market':m,'status':'unknown_or_stale','wall_research':None} for m in sorted(self.markets)]}
    def test_dedup_and_conflict(self):
        self.put('KRW-A',1,60000);self.put('KRW-A',1,60000)
        self.assertEqual(self.sink.unique,1)
        self.assertEqual(self.sink.trade['KRW-A'],2)
        with self.assertRaises(ValueError):self.put('KRW-A',1,60001)
    def test_incomplete_no_rest(self):
        self.put('KRW-A',1,60000)
        class Client:
            def get(self,*a,**k):raise AssertionError('Unexpected REST')
        r=assemble(Client(),self.sink,self.book('event_budget'),2,0)
        self.assertEqual(len(r['rows']),4)
        self.assertIsNone(r['joint'])
    def test_transient_partial_only_independent_diagnostic(self):
        self.put('KRW-A',0,59999)
        for i in range(1,4):self.put('KRW-A',i,i*MINUTE+1)
        self.put('KRW-A',4,245000)
        b=self.book('transport_ended')
        b['partial_reconcile_allowed']=True
        with patch('surge.realtime_universe_joint.reconcile',return_value={'rows':[]}) as rec:
            r=assemble(None,self.sink,b,1,0,clock=lambda:252000)
        self.assertEqual(r['status'],'partial_capture_diagnostic')
        self.assertIsNone(r['joint'])
        self.assertTrue(rec.called)
        self.assertTrue(all(x['flow_flags'] is None for x in r['rows']))
        self.assertFalse(r['promotion_allowed'])
        b['partial_reconcile_allowed']=False
        with patch('surge.realtime_universe_joint.reconcile') as rec:
            r=assemble(None,self.sink,b,1,0)
        rec.assert_not_called()
        self.assertEqual(r['status'],'incomplete_capture')
    def test_transient_without_closed_minutes_never_calls_rest(self):
        self.put('KRW-A',0,245000)
        b=self.book('receive_timeout')
        b['partial_reconcile_allowed']=True
        with patch('surge.realtime_universe_joint.reconcile') as rec:
            r=assemble(None,self.sink,b,1,0)
        rec.assert_not_called()
        self.assertEqual(r['status'],'incomplete_capture')
    def test_rotation_and_budget(self):
        rows=[{'market':m,'windows':{}} for m in sorted(self.markets)]
        obs={m:{'trade_events':0} for m in self.markets}
        a=verification_plan({'rows':rows},self.book(),obs,2,0)
        b=verification_plan({'rows':rows},self.book(),obs,2,1)
        self.assertEqual(len(a['selected']),2)
        self.assertEqual(a['rotation_markets'],['KRW-A'])
        self.assertEqual(b['rotation_markets'],['KRW-B'])
        self.assertEqual(len(set(a['selected'])),2)
    def test_real_pipeline_checked_and_unknown(self):
        self.put('KRW-A',0,59999)
        for i in range(1,4):self.put('KRW-A',i,i*MINUTE+1)
        self.put('KRW-A',4,245000)
        class Client:
            def get(self,path,**kw):
                if kw['market']!='KRW-A':return []
                return [dict(market='KRW-A',candle_date_time_utc=iso(t//1000),
                             opening_price=10,high_price=10,low_price=10,trade_price=10,
                             candle_acc_trade_volume=10,candle_acc_trade_price=100)
                        for t in (180000,120000,60000,0)]
        with patch('surge.realtime_reconcile.time.time_ns',return_value=251000000000):
            r=assemble(Client(),self.sink,self.book(),1,0,clock=lambda:252000)
        self.assertEqual(r['checked']['rows'][0]['counts'],{'aggregate_match':3})
        self.assertEqual(r['checked']['unchecked_markets'],['KRW-B','KRW-C','KRW-D'])
        self.assertEqual(len(r['joint']['rows']),4)
        self.assertTrue(all(not x['promotion_allowed'] for x in r['joint']['rows']))
    def test_bad_selection_rejected(self):
        from surge.realtime_reconcile import reconcile
        r={'mode':'research_only','closed_end_ms':60000,'decision_at_ms':70000,
           'first_received_ms':1,'last_received_ms':65000,'rows':[{'market':'KRW-A','windows':{}}]}
        with self.assertRaises(ValueError):reconcile(None,self.tape.db,r,1,selection=['KRW-B'])
    def test_expanded_rotation_coverage(self):
        names=['KRW-X%03d'%i for i in range(304)]
        t={'rows':[{'market':m,'windows':{}} for m in names]}
        b={'rows':[{'market':m} for m in names]}
        obs={m:{'trade_events':0} for m in names}
        covered=set()
        for slot in range(26):
            p=verification_plan(t,b,obs,48,slot)
            self.assertEqual(len(p['selected']),48)
            self.assertEqual(len(set(p['selected'])),48)
            self.assertEqual(len(p['rotation_markets']),12)
            self.assertIn(p['rotation_markets'][0],p['selected'][:3])
            covered.update(p['rotation_markets'])
        self.assertEqual(covered,set(names))
        with self.assertRaises(ValueError):verification_plan(t,b,obs,49,0)
if __name__=='__main__':unittest.main()
