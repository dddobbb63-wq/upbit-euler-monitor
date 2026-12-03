import unittest
from datetime import datetime,timezone
from surge.cross_venue import ASSETS,BASE,STEP
from surge.integrated_shadow import assemble,chain_observation,market_observation

def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()
T=18000
NOW=T+90
def observation(q=True):
    rows=[]
    for i in range(24):
        o=100 if i<21 else 100+(i-21)*.3
        c=o if i<21 else o+.3
        rows.append({'t':T-(24-i)*STEP,'o':o,'h':max(o,c)+.05,'l':min(o,c)-.05,
                     'c':c,'v':1 if i<21 else 3,'q':(1e6 if i<21 else 3e6) if q else None})
    return {'status':'ready','received_at_utc':iso(T+30),'observed_bars':24,'bars':rows}
def market():
    return {'mode':'cross_venue_snapshot_research_only','cutoff_utc':iso(T),
            'rows':{a:{v:observation(v!='coinbase') for v in BASE} for a in ASSETS}}
def chain():
    return {'mode':'finalized_onchain_activity_research_only',
            'windows':[{'end_utc':iso(T-900)}],
            'received_at_utc':iso(T-60),
            'tokens':{'LINK':{'activity_status':'observed','activity_anomaly':True}}}
class IntegratedTests(unittest.TestCase):
    def test_integrates_only_mapped_intersection(self):
        r=assemble(market(),chain(),NOW)
        self.assertEqual(r['coverage']['all_families_ready'],1)
        self.assertEqual(r['coverage']['domestic_candidates'],8)
        link=next(x for x in r['rows'] if x['asset']=='LINK')
        self.assertTrue(link['onchain']['activity_anomaly'])
        self.assertIsNone(link['onchain_score'])
        self.assertIsNone(link['production_signal'])
        self.assertEqual(r['chain_only_assets'],['AAVE','UNI'])
        self.assertFalse(r['promotion_allowed'])
    def test_missing_external_preserves_domestic(self):
        m=market();del m['rows']['LINK']['coinbase']
        r=assemble(m,None,NOW)
        self.assertIn('KRW-LINK',r['domestic_rank'])
        self.assertNotIn('KRW-LINK',r['counterfactual_market_rank'])
        self.assertEqual(r['coverage']['all_families_ready'],0)
    def test_future_receipts_and_stale_chain(self):
        o=observation();o['received_at_utc']=iso(NOW+1)
        self.assertEqual(market_observation(o,T,NOW)[0],'invalid_chronology')
        self.assertEqual(chain_observation(chain(),'LINK',T+4000)['status'],'stale')
        self.assertEqual(chain_observation(chain(),'LINK',T-100)['status'],'invalid_chronology')
    def test_gaps_and_duplicates(self):
        o=observation();o['bars'].pop(0);o['observed_bars']=23
        self.assertEqual(market_observation(o,T,NOW)[0],'insufficient')
        o=observation();o['bars'].append(o['bars'][0])
        self.assertEqual(market_observation(o,T,NOW)[0],'invalid_bar')
    def test_stale_market_no_candidates(self):
        r=assemble(market(),chain(),T+601)
        self.assertEqual(r['domestic_rank'],[])
        self.assertEqual(r['coverage']['domestic_ready'],0)
    def test_onchain_cannot_change_rank(self):
        a=assemble(market(),chain(),NOW);b=assemble(market(),None,NOW)
        self.assertEqual(a['domestic_rank'],b['domestic_rank'])
        self.assertEqual(a['counterfactual_market_rank'],b['counterfactual_market_rank'])
if __name__=='__main__':unittest.main()
