import unittest
from urllib.error import HTTPError

from flow_abc_study import TradeGate, build_record, flow_evidence, stratified, summary
from surge.cross_venue import Bar

T=1800000000
A,B,C,D=['KRW-'+s for s in 'ABCD']
WATCH=[{'market':m,'stratum':'upper' if i<2 else 'middle'} for i,m in enumerate((A,B,C,D))]


def bseries(close=102,priorhigh=101):
    return {t:Bar(t,100,priorhigh if t<T-300 else max(priorhigh,close),99,
                  close if t==T-300 else 100,1,10e6 if t>=T-900 else 2e6)
            for t in range(T-3600,T,300)}


def taped(m,verified=True,buybars=3):
    return {'status':'verified','positive_bars':buybars} if verified else {'status':'unreconciled_tape'}


class StudyTests(unittest.TestCase):
    def test_strata_bound_order_and_minimum_liquidity(self):
        names=['KRW-X'+str(i) for i in range(20)]
        meta=[{'market':m,'market_event':{'warning':False,'caution':{}}} for m in names]
        ticks=[{'market':m,'acc_trade_price_24h':(22-i)*1e9,'timestamp':T*1000-5}
               for i,m in enumerate(names)]
        r=stratified(meta,ticks,T)
        self.assertEqual([x['market'] for x in r],names[:4]+names[12:16])
        self.assertEqual([x['stratum'] for x in r],['upper']*4+['middle']*4)

    def test_common_support_then_sequence_then_confirmed_breakout(self):
        bars={A:bseries(105),B:bseries(104),C:bseries(103,104),D:bseries(102)}
        r=build_record(T,WATCH,bars,{A:taped(A,False),B:taped(B,buybars=1),
                                   C:taped(C,buybars=2),D:taped(D)},T+4)
        self.assertEqual(r['unfiltered_A_reference'],[A])
        self.assertEqual(r['selected'],{'A':[B],'B':[C],'C':[D]})
        self.assertEqual(r['eligible_counts'],{'A':3,'B':2,'C':1})
        self.assertFalse(r['promotion_allowed'])
        self.assertEqual(build_record(T,WATCH,bars,{},T+4)['selected']['A'],[])
        self.assertFalse(any(build_record(T,WATCH,bars,{B:taped(B)},T+46)['selected'].values()))

    def test_tape_reconciled_per_bar_and_ignores_future(self):
        bars=bseries()
        trades=[{'market':A,'timestamp':(T-(i+1)*300)*1000,'sequential_id':10-i,
                 'trade_price':100,'trade_volume':100000,'ask_bid':'BID' if i<2 else 'ASK'}
                for i in range(3)]
        future=dict(trades[0],timestamp=T*1000,sequential_id=11)
        out=flow_evidence(A,bars,T,lambda *a,**k:[future]+trades)
        self.assertEqual(out['status'],'verified')
        self.assertEqual(out['positive_bars'],2)
        self.assertEqual(out['net_buy_krw'],[-10e6,10e6,10e6])
        trades[-1]['timestamp']=trades[0]['timestamp']
        self.assertEqual(flow_evidence(A,bars,T,lambda *a,**k:trades,max_pages=1)['status'],'unreconciled_tape')

    def test_unknown_and_duplicates_never_count_as_selling(self):
        t={'market':A,'timestamp':(T-300)*1000,'sequential_id':1,'trade_price':100,
           'trade_volume':100000,'ask_bid':'BID'}
        self.assertEqual(flow_evidence(A,{},T,lambda *a,**k:[])['status'],'missing_candle_reference')
        self.assertEqual(flow_evidence(A,bseries(),T,lambda *a,**k:[t,t])['status'],
                         'invalid_or_unavailable_tape')

    def test_utc_rollover_fails_closed_without_wrong_day_query(self):
        def forbidden(*a,**k):
            self.fail('wrong date query')
        self.assertEqual(flow_evidence(A,{},T//86400*86400+300,forbidden)['status'],
                         'utc_rollover_tape_not_supported')

    def test_quota_halt_stops_future_public_calls(self):
        called=[]
        def bad(*a,**k):
            called.append(1)
            raise HTTPError('',429,'limit',None,None)
        gate=TradeGate(bad)
        for _ in range(2):
            with self.assertRaises(HTTPError):
                gate()
        self.assertEqual(called,[1])

    def test_equality_only_for_pairs_that_both_selected_and_outcomes_observed(self):
        bars={m:bseries() for m in (A,B,C,D)}
        ev={m:taped(m) for m in (A,B,C,D)}
        e=build_record(T,WATCH,bars,ev,T+4)
        e.update(published_at=T+4,recorded=True,selected={'A':[A],'B':[B],'C':[]})
        def fetch(v,m,s,end):
            if m==C:return {}
            return {t:Bar(t,100,106 if m==B else 103,99,100,1,100) for t in range(s,end,300)}
        with self.assertRaisesRegex(ValueError,'Unmatured'):
            summary([e],fetch,now=T+3600)
        r=summary([e],fetch,now=T+15000)
        self.assertEqual(r['equal_count_pairs']['AB']['changed_pick'],1)
        self.assertEqual(r['equal_count_pairs']['AB']['second_hits'],1)
        self.assertEqual(r['equal_count_pairs']['BC'],{})
        self.assertEqual(r['totals_same_max_one']['C']['silent_valid_cutoffs'],1)
        self.assertEqual(r['totals_same_max_one']['C']['missed_known_hit'],1)
        self.assertEqual(r['strata']['middle']['outcome_unknown'],1)
        self.assertFalse(r['simulated_return_included'])

    def test_unknown_pair_is_not_a_negative_pair(self):
        bars={m:bseries() for m in (A,B,C,D)}
        e=build_record(T,WATCH,bars,{m:taped(m) for m in bars},T+4)
        e.update(published_at=T+4,recorded=True,selected={'A':[A],'B':[B],'C':[]})
        def fetch(v,m,s,end):
            return {} if m==A else {t:Bar(t,100,103,99,100,1,100) for t in range(s,end,300)}
        r=summary([e],fetch,now=T+15000)
        self.assertEqual(r['equal_count_pairs']['AB'],{'unknown':1})
