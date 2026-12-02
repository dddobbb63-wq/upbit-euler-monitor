import unittest
from surge.market import iso
from surge.readable_snapshot import summarize

T=3600
def row(m='KRW-UP2',eligible=True,signal=False):
    return dict(market=m,score=60,signal_eligible=eligible,signal=signal,
        as_of_utc=iso(T),available_at_utc=iso(T+100),
        data_quality={'h1':{'contiguous':20,'api_error':None}},
        forecast={'surge_4h':80},filters={'reliability':'pass' if eligible else 'insufficient'},
        trade_flow={'status':'missing','buy_value_share':.99,'cvd_krw':999},
        timeframes={'h1':{'rvol20':3},'m15':{'rvol20':2}})

class ReadableTests(unittest.TestCase):
    def test_watch_not_signal_and_stable_excluded(self):
        r=summarize([row(),row('KRW-USDT',signal=True),row('KRW-POD',False)],T+120,'sha')
        self.assertEqual(r['current_signal_count'],0)
        self.assertEqual([x['market'] for x in r['rankings']['eligible_score']],['KRW-UP2'])
        self.assertEqual(r['rankings']['blocked_abnormal_h1'][0]['market'],'KRW-POD')
        self.assertIsNone(r['rankings']['eligible_score'][0]['flow']['buy_share'])
    def test_stale_does_not_mean_zero_signals(self):
        r=summarize([row(signal=True)],T+3600,'sha')
        self.assertIsNone(r['current_signal_count'])
        self.assertEqual(r['source_signal_count'],1)
        self.assertEqual(r['rankings']['production_signals'],[])
    def test_quality_and_mixed_cutoff(self):
        a=row();a['data_quality']['h1']['api_error']='failed'
        self.assertIn('fresh_coverage_below_95pct',summarize([a],T+120,'sha')['quality_reasons'])
        b=row('KRW-POD');b['available_at_utc']=iso(T+101)
        with self.assertRaises(ValueError):summarize([a,b],T+120,'sha')
    def test_verified_flow_and_no_forecast(self):
        a=row();a['forecast']=None
        a['trade_flow']={'status':'verified','cvd_krw':12,'buy_value_share':.6}
        r=summarize([a],T+120,'sha')
        self.assertFalse(r['rankings']['eligible_forecast'])
        self.assertEqual(r['rankings']['verified_positive_flow'][0]['flow']['cvd_krw'],12)
if __name__=='__main__':unittest.main()
