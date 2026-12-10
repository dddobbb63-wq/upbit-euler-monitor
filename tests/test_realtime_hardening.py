import unittest
from surge.realtime_external_signed import signed_metrics
from surge.realtime_universe_smoke import InventorySink
from surge.realtime_cohort import aggregate
from surge.realtime_rotation import metrics,HORIZON
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open

class HardeningTests(unittest.TestCase):
    def test_signed_quote(self):
        rows=[]
        for i in range(24):
            t=i*300000;recent=i>=21;q=300 if recent else 100
            rows.append([t,'100','102','99','101','10',t+299999,str(q),10,'5',str(q*.7 if recent else q*.5),'0'])
        f=signed_metrics(rows,'BTC',7200)
        self.assertTrue(f['research_flag'])
        rows[-1][10]='400'
        with self.assertRaises(ValueError):signed_metrics(rows,'BTC',7200)
    def test_inventory_observed_not_assumed(self):
        s=InventorySink({'KRW-A','KRW-B'})
        s.write('{"type":"trade","trade":["KRW-A"]}')
        s.write('{"type":"book","book":{"market":"KRW-A"}}')
        r=s.summary({'rows':[{'market':'KRW-A'},{'market':'KRW-B'}],'event_count':2,'termination':'duration_limit'})
        self.assertEqual(r['states'],{'both_observed':1,'unobserved':1})
        self.assertFalse(r['complete_trade_coverage_proven'])
    def pair(self,aid,pub):
        p={'rows':{'KRW-A':{'flow':True,'joint':True,'combined':None,'status':'joint_research_watch'}}}
        e=next_open(pub,300);o={'KRW-A':{'status':'positive','exit':e+300}}
        return {'artifact_id':aid,'prediction':p,'grade':{'publication':pub,'entry':e,'end':e+HORIZON,
                'prediction_sha256':digest(p),'outcomes':o,'metrics':metrics(p,o,pub)}}
    def test_overlap_and_no_promotion(self):
        r=aggregate([self.pair(1,600),self.pair(2,900),self.pair(3,18000)])
        self.assertEqual(r['accepted'],2)
        self.assertEqual(r['overlap_excluded'],[2])
        self.assertFalse(r['sample_gate_met'])
        self.assertFalse(r['promotion_allowed'])
    def test_duplicate_and_tamper(self):
        x=self.pair(1,600)
        with self.assertRaises(ValueError):aggregate([x,x])
        x['grade']['prediction_sha256']='bad'
        with self.assertRaises(ValueError):aggregate([x])
    def test_external_signed_priority_budget(self):
        from surge.realtime_rotation import external
        from unittest.mock import patch
        calls=[]
        def fetch(v,a,*args):calls.append((a,v));return {}
        def signed(a,*args):calls.append((a,'binance'));return []
        with patch('surge.realtime_rotation.time.sleep'):
            r=external(['KRW-BTC','KRW-ETH','KRW-SOL','KRW-LINK','KRW-UNKNOWN'],7200,fetch,lambda:7201,signed)
        self.assertEqual(calls,[('BTC','binance'),('BTC','coinbase'),('ETH','binance'),('ETH','coinbase'),('SOL','binance'),('BTC','bithumb')])
        self.assertEqual(r['calls'],6)
        self.assertEqual(r['rows']['KRW-LINK']['binance']['status'],'budget_or_deadline')
        self.assertEqual(r['rows']['KRW-UNKNOWN']['binance']['status'],'unmapped')
    def test_external_block_and_deadline(self):
        from surge.realtime_rotation import external
        from urllib.error import HTTPError
        from unittest.mock import patch
        calls=[]
        def signed(a,*args):
            calls.append(a);raise HTTPError('https://example.invalid',429,'rate',None,None)
        with patch('surge.realtime_rotation.time.sleep'):
            r=external(['KRW-BTC','KRW-ETH','KRW-SOL'],7200,lambda *a:{},lambda:7201,signed)
            self.assertEqual(calls,['BTC'])
            self.assertEqual(r['rows']['KRW-ETH']['binance']['status'],'venue_halted')
            self.assertEqual(r['calls'],4)
            times=iter([7200,7230])
            r=external(['KRW-BTC'],7200,lambda *a:self.fail(),lambda:next(times),lambda *a:self.fail())
            self.assertEqual(r['calls'],0)
    def test_chain_receipt_revalidation(self):
        from surge.onchain_erc20 import collect,iso
        from surge.realtime_chain_context import context
        from test_onchain_erc20 import FakeClient
        from copy import deepcopy
        s=collect(FakeClient(),block_count=3)
        s['received_at_utc']=iso(6010)
        record={'status':'received','source':s}
        a=context(record,'KRW-LINK',6000,6011)
        self.assertEqual(a['status'],'partial_tagged_scope')
        self.assertIsNone(a['direction'])
        self.assertFalse(a['exchange_wide_coverage_proven'])
        self.assertIsNone(a['flows']['coinbase']['boundary_net_raw'])
        self.assertEqual(context(record,'KRW-LINK',6000,6005)['status'],'unaligned_or_stale')
        for field,value in [('parent','0x'+'0'*64),('timestamp',1)]:
            bad=deepcopy(record);bad['source']['headers'][1][field]=value
            self.assertEqual(context(bad,'KRW-LINK',6000,6011)['status'],'invalid_observation')
        bad=deepcopy(record);bad['source']['summary']['LINK']['counts']={'mint':1}
        self.assertEqual(context(bad,'KRW-LINK',6000,6011)['status'],'invalid_observation')
    def test_lane_miss_attribution(self):
        rows={
          'KRW-A':{'status':'flow_unknown','flow':None,'joint':None,'combined':None},
          'KRW-B':{'status':'flow_not_confirmed','flow':False,'joint':False,'combined':False},
          'KRW-C':{'status':'flow_only_book_unknown','flow':True,'joint':None,'combined':None},
          'KRW-D':{'status':'joint_research_watch','flow':True,'joint':True,'combined':None},
          'KRW-E':{'status':'joint_research_watch','flow':True,'joint':True,'combined':False}}
        outcomes={m:{'status':'positive','exit':1000} for m in rows}
        a=metrics({'rows':rows},outcomes,600)
        self.assertEqual(a['lane_miss_attribution']['combined'],{'flow_unknown':1,'flow_rule_rejected':1,'book_unknown':1,'external_unknown':1,'external_rule_rejected':1})
        self.assertEqual(sum(a['lane_miss_attribution']['joint'].values()),a['groups']['joint']['known_missed'])
    def test_matched_filter_and_unknown_retention(self):
        from surge.realtime_cohort import compare
        p=self.pair(1,600);rows=p['prediction']['rows'];out=p['grade']['outcomes']
        rows['KRW-A']['combined']=True;out['KRW-A']['net_return']=.02
        rows['KRW-B']={'flow':True,'joint':True,'combined':False,'status':'joint_research_watch'}
        out['KRW-B']={'status':'unknown'}
        rows['KRW-C']={'flow':True,'joint':True,'combined':None,'status':'joint_research_watch'}
        out['KRW-C']={'status':'positive','exit':1000}
        r=compare([p],'joint','combined')
        self.assertEqual(r['common_support'],2)
        self.assertEqual(r['baseline']['n'],2)
        self.assertEqual(r['conservative_hit_retention'],.5)
        self.assertFalse(r['research_gate_met'])
        self.assertFalse(r['promotion_allowed'])
    def test_nested_filter_integrity(self):
        from surge.realtime_cohort import compare
        p=self.pair(1,600);p['prediction']['rows']['KRW-A']['flow']=False
        # Add a baseline observation so the comparison is active.
        p['prediction']['rows']['KRW-B']={'flow':True,'joint':False}
        p['grade']['outcomes']['KRW-B']={'status':'negative'}
        with self.assertRaises(ValueError):compare([p],'flow','joint')
if __name__=='__main__':unittest.main()
