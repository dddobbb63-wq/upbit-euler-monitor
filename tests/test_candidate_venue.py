import unittest
from unittest.mock import patch
from surge.candidate_venue import assemble,targets,observe,VENUES,MAX_EXTERNAL
from surge.cross_venue import iso
T=18000

def fixture():
    pred={'status':'ready','cutoff':T,'generated_at':T+30,'ready_assets':['KRW-LINK','KRW-BIGTIME','KRW-X'],
          'rows':[{'asset':'KRW-LINK','score':65,'accepted':{'close_040':True}},
                  {'asset':'KRW-X','score':70,'accepted':{'close_040':True}}]}
    source={'listing':{'KRW-LINK':{'english_name':'Chainlink'},
                       'KRW-BIGTIME':{'english_name':'Big Time'},'KRW-X':{'english_name':'Unknown'}},
            'logical_requests':4}
    return source,pred

def record(v):
    market='KRW-LINK' if v=='bithumb' else 'LINKUSDT' if v=='binance' else 'LINK-USD'
    row={'status':True,'name':'Chainlink','caution':None} if v=='bithumb' else {'status':True,'base':'LINK','quote':'USDT' if v=='binance' else 'USD'}
    bars=[{'t':t,'o':100,'h':101,'l':99,'c':101,'v':1 if t<T-900 else 3,'q':100 if v!='coinbase' else None}
          for t in range(T-7200,T,300)]
    return {'market':market,'mapping_status':'provisional_mapping','status':'ready',
            'listing':{'status':'received','received_at_utc':iso(T+40),'entries':{market:row}},
            'received_at_utc':iso(T+50),'observed_bars':24,'bars':bars}

class CandidateVenueTests(unittest.TestCase):
    def test_pool_and_control_separation(self):
        source,pred=fixture()
        self.assertEqual(targets(source,pred),(['KRW-X','KRW-LINK'],['KRW-BIGTIME'],['KRW-LINK','KRW-BIGTIME']))
        source['listing']['KRW-LINK']['english_name']='Wrong'
        self.assertEqual(targets(source,pred)[2],['KRW-BIGTIME'])
    def test_observation(self):
        r=record('binance');status,m=observe('LINK','binance',r,T,T+60)
        self.assertEqual(status,'observed')
        self.assertTrue(m['positive_confirmation'])
        r['market']='WRONG'
        with self.assertRaises(ValueError):observe('LINK','binance',r,T,T+60)
    def test_unknown_not_negative_and_controls_not_ranked(self):
        source,pred=fixture()
        source['listing']['KRW-BIGTIME']['english_name']='Wrong'
        snap={'market':source,'domestic_prediction':pred,'external':{'calls':5,'rows':{'KRW-LINK':{v:record(v) for v in VENUES}}}}
        with patch('surge.candidate_venue.predict_market',return_value=pred):
            r=assemble(snap,T+60)
            self.assertEqual(r['rankings']['domestic_all'],['KRW-X'])
            self.assertEqual(r['rankings']['overseas_common'],['KRW-LINK'])
            self.assertFalse(r['competitive'])
            snap['external']['rows']['KRW-LINK']['coinbase']['status']='insufficient'
            r=assemble(snap,T+60)
            self.assertEqual(r['rankings']['overseas_common'],[])
            self.assertEqual(r['rankings']['domestic_common'],[])
            self.assertIsNone(next(x for x in r['rows'] if x['asset']=='KRW-LINK')['overseas_bonus'])
    def test_budget_rejected(self):
        source,pred=fixture()
        with patch('surge.candidate_venue.predict_market',return_value=pred):
            with self.assertRaises(ValueError):assemble({'market':source,'domestic_prediction':pred,'external':{'calls':MAX_EXTERNAL+1,'rows':{}}},T+60)
    def test_reviewed_extension_does_not_mutate_frozen_cohort(self):
        from surge.altcoin_coverage import PROJECTS
        from surge.candidate_identity import NAMES,pair,mapped
        self.assertNotIn('XPL',PROJECTS)
        self.assertNotIn('PROM',PROJECTS)
        self.assertEqual(NAMES['XPL'],('plasma',))
        self.assertEqual(pair('PROM','binance'),'PROMUSDT')
        self.assertEqual(mapped('XPL','coinbase',{}),'pair_not_listed')
        self.assertEqual(mapped('XPL','coinbase',{'XPL-USD':{'status':True,'base':'XPL','quote':'USDC'}}),'pair_identity_mismatch')
        self.assertEqual(mapped('PROM','bithumb',{'KRW-PROM':{'status':True,'name':'Other Prom','caution':None}}),'project_name_unconfirmed')
        self.assertEqual(mapped('PROM','bithumb',{'KRW-PROM':{'status':True,'name':'Prom','caution':'CAUTION'}}),'market_caution')
        self.assertEqual(mapped('XPL','binance',{'XPLUSDT':{'status':True,'base':'XPL','quote':'USDT'}}),'provisional_mapping')
    def test_new_candidate_names(self):
        source,pred=fixture()
        source['listing']['KRW-XPL']={'english_name':'Plasma'}
        pred['rows'][0]['asset']='KRW-XPL'
        self.assertIn('KRW-XPL',targets(source,pred)[2])
        source['listing']['KRW-XPL']['english_name']='Other Plasma'
        self.assertNotIn('KRW-XPL',targets(source,pred)[2])
if __name__=='__main__':unittest.main()
