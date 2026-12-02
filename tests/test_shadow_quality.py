import unittest
from surge.shadow_quality import quality,phase,price_check,recovery_needed
class QualityTests(unittest.TestCase):
    def row(self,market='KRW-A',fresh=True):
        return {'market':market,'price':100,'data_quality':{'h1':{'contiguous':int(fresh),'api_error':None}}}
    def test_quality(self):
        self.assertEqual(quality([self.row()],3600,3700)['reasons'],[])
        self.assertIn('previous_hour_snapshot',quality([self.row()],3600,7200)['reasons'])
        self.assertIn('stale_source',quality([self.row()],3600,9001)['reasons'])
        self.assertIn('low_market_coverage',quality([self.row(fresh=False)],3600,3700)['reasons'])
    def test_recovery(self):
        self.assertTrue(recovery_needed({'market_count':100,'fresh_h1_count':89},100))
        self.assertTrue(recovery_needed({'market_count':100,'fresh_h1_count':99},4500))
        self.assertFalse(recovery_needed({'market_count':100,'fresh_h1_count':95},4499))
    def test_phase(self):
        r={'timeframes':{'h1':{'rsi':70,'rvol20':7,'cmf':.2},'h4':{'breakout20':True}},'trade_flow':{'status':'verified','buy_value_share':.6}}
        self.assertEqual(phase(r)['phase'],'late_or_chase_risk')
        r['timeframes']['h1'].update(rsi=55,rvol20=2)
        self.assertEqual(phase(r)['phase'],'early_accumulation_watch')
        r['trade_flow']={'status':'missing','buy_value_share':.9}
        self.assertIn('trade_flow_unverified',phase(r)['risk'])
    def test_price_check(self):
        r=self.row();t={'market':'KRW-A','trade_price':104,'trade_timestamp':100000}
        self.assertEqual(price_check([r],['KRW-A'],[t],101)['KRW-A']['status'],'price_moved')
        self.assertEqual(price_check([r],['KRW-A'],[t],221)['KRW-A']['status'],'unverified_or_old_trade')
        self.assertEqual(price_check([r],['KRW-A'],[],101)['KRW-A']['status'],'unverified_or_old_trade')

    def test_dormant_watch(self):
        from surge.shadow_quality import dormant_watch
        r={'timeframes':{'h4':{'rvol20':.057,'bb_prior_width_percentile':.1},'day':{'rvol20':.29}},'data_quality':{'h4':{'contiguous':20},'day':{'contiguous':20}}}
        self.assertEqual(dormant_watch(r)['status'],'dormant_base_watch')
        r['data_quality']['h4']['api_error']='timeout'
        self.assertEqual(dormant_watch(r)['status'],'unconfirmed')
        self.assertEqual(dormant_watch({})['status'],'unconfirmed')
