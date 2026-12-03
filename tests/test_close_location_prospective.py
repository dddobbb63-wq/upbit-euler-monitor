import unittest
from unittest.mock import patch
from surge.close_location_prospective import predict,validate
from surge.altcoin_coverage import PROJECTS
from surge.cross_venue import iso
T=18000
def snapshot():
    return {'mode':'altcoin_mapping_coverage_research_only','cutoff_utc':iso(T),
            'rows':{a:{} for a in PROJECTS}}
def features(loc):
    return {'turnover':2e6,'recent_return':.01,'hour_return':.01,
            'close_vs_base_high':.005,'up_closes':2,'close_location':loc,
            'base_range':.02,'base_return':.01,'relative_turnover':2.}

class CloseProspectiveTests(unittest.TestCase):
    def test_empty_not_ready(self):
        r=predict(snapshot(),T+60)
        self.assertEqual(r['status'],'insufficient')
        self.assertEqual(r['rankings'],{'baseline':[],'close_040':[]})
        with self.assertRaises(ValueError):validate(snapshot(),r,{'published_at':T+80},T+100)
    def test_fixed_comparison_and_receipt(self):
        s=snapshot();s['rows']['UNI']['upbit']={'test':True}
        bars={k:object() for k in range(T-7200,T,300)}
        with patch('surge.close_location_prospective.market_observation',side_effect=lambda r,*a:('ready',bars) if r else ('unavailable',{})),patch('surge.close_location_prospective.domestic_bars',return_value=bars),patch('surge.close_location_prospective.features',return_value=features(.45)):
            r=predict(s,T+60)
            self.assertEqual(r['rankings']['baseline'],[])
            self.assertEqual(r['rankings']['close_040'],['UNI'])
            self.assertEqual(validate(s,r,{'published_at':T+80},T+100),T+80)
            with self.assertRaises(ValueError):validate(s,r,{'published_at':T+601},T+700)
            r['rankings']['baseline']=['UNI']
            with self.assertRaises(ValueError):validate(s,r,{'published_at':T+80},T+100)
if __name__=='__main__':unittest.main()
