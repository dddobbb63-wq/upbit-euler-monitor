import unittest
from unittest.mock import Mock,patch
from urllib.error import HTTPError
from surge import model_external_context as m
from surge.cross_venue import Bar,STEP,iso

T=1796936400
NOW=T+600
def fixture(markets=('KRW-LINK','KRW-AVAX','KRW-ONDO')):
    return {'as_of_utc':iso(T),'available_at_utc':iso(T+60),'market_count':100,
            'fresh_h1_count':100,'api_errors':{},'forecast_watch':{'rankings':{
                'surge_4h':[{'market':x,'score':90-i} for i,x in enumerate(markets)]}}}
def bars(venue,asset,start,end):
    return {t:Bar(t,100,102,99,101,10,1000) for t in range(start,end,STEP)}
class ContextTests(unittest.TestCase):
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_stale_model_makes_no_requests(self,integrity):
        fetch=Mock();chain=Mock()
        r=m.capture(fixture(),[],clock=lambda:T+3601,sleep=lambda x:None,fetch=fetch,chain_fetch=chain)
        self.assertEqual(r['plan']['status'],'hold')
        fetch.assert_not_called();chain.assert_not_called()
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_rank_and_mapping(self,integrity):
        fetch=Mock(side_effect=bars);chain=Mock(side_effect=OSError())
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=fetch,chain_fetch=chain)
        self.assertEqual([x['market'] for x in r['rows']],['KRW-LINK','KRW-AVAX','KRW-ONDO'])
        self.assertEqual(fetch.call_count,6)
        self.assertEqual(r['rows'][2]['venues']['binance']['status'],'unmapped')
        self.assertEqual(r['rows'][0]['venues']['binance']['status'],'ready')
        self.assertFalse(r['promotion_allowed'])
        self.assertFalse(r['production_score_changed'])
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_rate_limit_halts_venue(self,integrity):
        def request(v,a,s,e):
            if v=='binance':raise HTTPError('',429,'limited',{},None)
            return bars(v,a,s,e)
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=request,chain_fetch=lambda:None)
        self.assertEqual(r['rows'][0]['venues']['binance']['status'],'http_error')
        self.assertEqual(r['rows'][1]['venues']['binance']['status'],'venue_halted')
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_finalized_chain_never_directional(self,integrity):
        from surge.onchain_erc20 import TOKENS,RPC
        c={'mode':'finalized_erc20_research_only','chain_id':1,'source':RPC,
           'end_utc':iso(NOW-900),'received_at_utc':iso(NOW),
           'summary':{'LINK':{'contract':TOKENS['LINK'],'counts':{'unattributed_transfer':2},
                   'gross_amount_raw_by_kind':{'unattributed_transfer':'10'}}}}
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=bars,chain_fetch=lambda:c)
        x=r['rows'][0]['chain']
        self.assertEqual(x['status'],'gross_activity_only')
        self.assertIsNone(x['exchange_netflow'])
        self.assertEqual(x['direction'],'unknown')
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_excluded_reference_preserves_source_rank(self,integrity):
        r=m.plan(fixture(('KRW-USDT','KRW-LINK','KRW-ENS')),[],NOW)
        self.assertEqual([(x['market'],x['source_rank']) for x in r['selected']],[('KRW-LINK',2),('KRW-ENS',3)])
    @patch.object(m,'publication_integrity',return_value={'findings':['mixed_publication_timestamps']})
    def test_integrity_failure_blocks(self,integrity):
        r=m.capture(fixture(),[],clock=lambda:NOW,fetch=Mock())
        self.assertEqual(r['plan']['status'],'hold')
