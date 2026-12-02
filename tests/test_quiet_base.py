import unittest
from surge.quiet_base import diagnose,watch

def example():
    return {'market':'KRW-POD','score':3.31,'trade_warning':False,'price':100,'last_closed_price':100,
      'filters':{'chase':'pass','liquidity':'low','reliability':'insufficient','long_trend':'insufficient'},
      'data_quality':{'day':{'contiguous':45},'h4':{'contiguous':100},'h1':{'contiguous':5,'no_trade_intervals':1},'m15':{'contiguous':5,'unverified_intervals':1}},
      'timeframes':{'day':{'bb_prior_width_percentile':.075,'obv_trend20':.4689,'rvol20':.29,'cmf':-.204},
                    'h4':{'bb_prior_width_percentile':.10,'macd_hist':1.15,'cmf':-.397,'wyckoff':{'range_base':True}},
                    'h1':{'return_1':0}},'trade_flow':{'status':'missing'}}

class QuietBaseTests(unittest.TestCase):
    def test_sparse_research_only(self):
        r=example();d=diagnose(r)
        self.assertEqual(d['status'],'quiet_base_watch')
        self.assertFalse(d['signal_eligible'])
        self.assertIn('day_negative_cmf',d['risks'])
        self.assertIn('m15_unverified_intervals',d['risks'])
        self.assertEqual(watch([r])['rankings'][0]['market'],'KRW-POD')
    def test_late_not_ranked(self):
        r=example();r['timeframes']['h1']['return_1']=.09
        self.assertEqual(diagnose(r)['status'],'late_confirmation')
        self.assertEqual(watch([r])['rankings'],[])
        r=example();r['price']=128
        self.assertEqual(diagnose(r)['status'],'late_confirmation')
    def test_missing_or_bad_history(self):
        r=example();r['timeframes']['day']['obv_trend20']=None
        self.assertEqual(diagnose(r)['status'],'insufficient_pattern')
        r=example();r['data_quality']['day']['contiguous']=10
        self.assertEqual(diagnose(r)['status'],'blocked')
        r=example();r['aggregate_mismatches']=[{}]
        self.assertEqual(diagnose(r)['status'],'blocked')
    def test_warning_stable_and_surveillance(self):
        for update in ({'trade_warning':True},{'trade_warning':None},{'market':'KRW-USDT'},{'market_alerts':['DEPOSIT_AMOUNT_SOARING']}):
            r=example();r.update(update);self.assertEqual(diagnose(r)['status'],'blocked')
    def test_unknown_timing(self):
        r=example();r['filters']['chase']='insufficient'
        self.assertEqual(diagnose(r)['status'],'timing_unconfirmed')
        r=example();r['price']=None
        self.assertEqual(diagnose(r)['status'],'timing_unconfirmed')
