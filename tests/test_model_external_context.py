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
        self.assertEqual(fetch.call_count,9)
        self.assertEqual(r['rows'][0]['aligned_spot_venues'],['bithumb','binance','coinbase'])
        self.assertEqual(r['rows'][2]['venues']['upbit']['status'],'ready')
        self.assertEqual(r['rows'][2]['aligned_spot_venues'],[])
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
        self.assertTrue(x['explorer_url'].startswith('https://etherscan.io/token/'))
    @patch.object(m,'publication_integrity',return_value={'findings':['mixed_publication_timestamps']})
    def test_integrity_failure_blocks(self,integrity):
        r=m.capture(fixture(),[],clock=lambda:NOW,fetch=Mock())
        self.assertEqual(r['plan']['status'],'hold')

    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_reference_excluded_and_source_rank_preserved(self,integrity):
        p=m.plan(fixture(('KRW-USDT','KRW-LINK','KRW-ONDO')),[],NOW)
        self.assertEqual([(r['market'],r['source_rank']) for r in p['selected']],[('KRW-LINK',2),('KRW-ONDO',3)])
        with self.assertRaises(ValueError):m.plan(fixture(('KRW-LINK','KRW-LINK')),[],NOW)
    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_local_missing_means_no_aligned_comparison(self,integrity):
        def get(v,a,s,e):return {} if v=='upbit' else bars(v,a,s,e)
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=get,chain_fetch=lambda:None)
        self.assertEqual(r['rows'][0]['aligned_spot_venues'],[])
    @patch.object(m.subprocess,'run')
    def test_source_bytes_verified_before_capture(self,run):
        ref='a'*40
        run.side_effect=[Mock(stdout=b'report'),Mock(stdout=b'scores')]
        m.verify_source(ref,b'report',b'scores')
        self.assertEqual(run.call_count,2)
        run.reset_mock(side_effect=True)
        run.return_value=Mock(stdout=b'other')
        with self.assertRaises(ValueError):m.verify_source(ref,b'report',b'scores')
        with self.assertRaises(ValueError):m.verify_source('main',b'report',b'scores')

    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_aligned_diagnostics_never_backdates(self,integrity):
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=bars,chain_fetch=lambda:None)
        d=r['aligned_diagnostics']
        self.assertEqual(d['selected_count'],3)
        self.assertEqual(d['markets_with_aligned_spot'],2)
        self.assertEqual(d['venue_status_counts']['binance'],{'ready':2,'unmapped':1})
        self.assertEqual(d['rows'][0]['comparisons']['binance']['return_15m_difference_pp'],0)
        self.assertFalse(d['rows'][0]['eligible_at_original_model_publication'])
        self.assertFalse(d['actual_context_publication_verified'])
        self.assertIsNone(d['rows'][0]['chain_directional_feature'])

    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_aligned_diagnostics_bad_identity_and_future_receipt(self,integrity):
        from surge.aligned_context_diagnostics import diagnose
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=bars,chain_fetch=lambda:None)
        v=r['rows'][0]['venues']
        v['binance']['instrument']='WRONGUSDT'
        v['coinbase']['received_at_utc']=iso(NOW+1)
        d=diagnose(r,m.ts,m.MAX_CONTEXT_AGE)['rows'][0]
        self.assertEqual(d['comparison_states']['binance'],'identity_unverified')
        self.assertEqual(d['comparison_states']['coinbase'],'timestamp_unverified')
        self.assertEqual(d['aligned_venue_count'],1)

    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_aligned_diagnostics_missing_local_and_quote(self,integrity):
        from surge.aligned_context_diagnostics import diagnose
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=bars,chain_fetch=lambda:None)
        v=r['rows'][0]['venues']
        v['coinbase']['features']['relative_quote_turnover']=None
        d=diagnose(r,m.ts,m.MAX_CONTEXT_AGE)['rows'][0]
        self.assertIsNone(d['comparisons']['coinbase']['relative_quote_turnover_external'])
        v['upbit']['status']='insufficient_or_late'
        d=diagnose(r,m.ts,m.MAX_CONTEXT_AGE)['rows'][0]
        self.assertEqual(d['comparisons'],{})
        self.assertEqual(d['comparison_states']['binance'],'local_reference_unavailable')

    @patch.object(m,'publication_integrity',return_value={'findings':[]})
    def test_aligned_diagnostics_invalid_features(self,integrity):
        from surge.aligned_context_diagnostics import diagnose
        r=m.capture(fixture(),[],clock=lambda:NOW,sleep=lambda x:None,fetch=bars,chain_fetch=lambda:None)
        r['rows'][0]['venues']['binance']['features']['relative_base_volume']=-1
        d=diagnose(r,m.ts,m.MAX_CONTEXT_AGE)['rows'][0]
        self.assertEqual(d['comparison_states']['binance'],'invalid_features')
