import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from urllib.error import HTTPError

from flow_paper_pilot import BookGate, decision, evaluate, exit_snapshot, grade_directory, save, universe
from flow_ledger import digest
from surge.cross_venue import Bar

CUT=1800000000
M='KRW-ABC'


def data(cutoff=CUT):
    return {t:Bar(t,100,102,99,101 if i>=9 else 100,10,12e6 if i>=9 else 4e6)
            for i,t in enumerate(range(cutoff-3600,cutoff,300))}


class PilotTest(unittest.TestCase):
    def test_universe_excludes_pegged_warning_and_stale(self):
        markets=[M,'KRW-BTC','KRW-USDC','KRW-PAXG','KRW-WARN','KRW-DIFF','KRW-STALE']
        meta=[{'market':m,'market_event':{'warning':m=='KRW-WARN','caution':
              {'GLOBAL_PRICE_DIFFERENCES':m=='KRW-DIFF'}}} for m in markets]
        ticks=[{'market':m,'acc_trade_price_24h':1e9,'timestamp':(CUT-(61 if m=='KRW-STALE' else 1))*1000}
               for m in markets]
        self.assertEqual([r['market'] for r in universe(meta,ticks,CUT)],[M])

    def test_causal_signal_and_stale_publication(self):
        w=[{'market':M}]
        b=data()
        result=decision(CUT,w,{M:b},CUT+10)
        self.assertEqual(result['selected'],[M])
        self.assertFalse(result['order_allowed'])
        self.assertEqual(decision(CUT,w,{M:b},CUT+46)['selected'],[])
        self.assertEqual(decision(CUT,w,{M:b},CUT+10,control=True)['selected'],[])
        b.pop(CUT-300)
        b[CUT]=Bar(CUT,90,130,90,130,10,1e9)
        self.assertEqual(decision(CUT,w,{M:b},CUT+10)['rows'][0]['status'],'missing_completed_bars')

    def test_decision_is_not_overwritten(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'intent.json'
            save(f,{'test':True})
            with self.assertRaises(FileExistsError):
                save(f,{'test':False})

    def test_round_trip_cost_size_and_missing_exit(self):
        screen=SimpleNamespace(FEE=.001, ORDER_KRW=1000, levels=lambda *a:([],[(112,100)]),
                               sweep_bids=lambda bids,units:sum([bids[0][0]*units]))
        report={'slots':{'1':{'rows':[{'market':M,'status':'paper_pass','entry_vwap_krw':100}]},
                         '3':{'rows':[{'market':M,'status':'blocked','reasons':['chase']}]}}}
        self.assertEqual(evaluate(report,M,{},screen)['1']['status'],'unknown')
        out=evaluate(report,M,{'book':{'market':M},'observed_ms':1},screen)
        self.assertAlmostEqual(out['1']['net_return'],1.12*.999/1.001-1)
        self.assertEqual(out['3']['status'],'blocked')
        screen.sweep_bids=lambda *a:None
        self.assertEqual(evaluate(report,M,{'book':{'market':M},'observed_ms':1},screen)['1']['status'],'unknown')

    def test_exit_tries_only_for_post_target_quote(self):
        start=CUT*1000
        now=[start]
        def sleep(sec):now[0]+=round(sec*1000)
        def fetch(*a,**k):
            return [{'market':M,'timestamp':start-1 if now[0]==start else now[0]}]
        s=SimpleNamespace(levels=lambda *a:None)
        r=exit_snapshot(M,start,s,fetch,clock=lambda:now[0],sleep=sleep)
        self.assertEqual(r['book']['timestamp'],start+2000)
        self.assertEqual(exit_snapshot(M,start,s,fetch,clock=lambda:start+11000,sleep=sleep)['reason'],
                         'no_valid_exit_quote')

    def test_restricted_feed_stays_off_for_all_cohorts(self):
        calls=[]
        def fail(*a,**k):
            calls.append(1)
            raise HTTPError('',429,'limit',None,None)
        wrapped=BookGate(fail)
        for _ in (1,2):
            with self.assertRaises(HTTPError):
                wrapped()
        self.assertEqual(len(calls),1)

    def test_grade_rejects_tampering_before_making_a_request(self):
        with TemporaryDirectory() as d:
            root=Path(d)/'evidence'; root.mkdir()
            key=root/str(CUT); key.mkdir()
            candles={M:[{"price":100}]}
            intent={'cutoff':CUT,'selected':[],'candles_sha256':digest(candles)}
            save(key/'candles.json',candles)
            save(key/'decision.json',intent)
            save(key/'receipt.json',{'published_at':CUT+2,'sha256':digest(intent)})
            grade_directory(root,Path(d)/'good',None,None)
            report=json.loads((Path(d)/'good'/'summary.json').read_bytes())
            self.assertEqual(report['cohorts_evaluated'],0)
            self.assertFalse(report['promotion_allowed'])
            (key/'candles.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'evidence mismatch'):
                grade_directory(root,Path(d)/'bad',None,None)
