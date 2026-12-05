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
        r={'timeframes':{'h4':{'rvol20':.057,'bb_prior_width_percentile':.1},'day':{'rvol20':.29}},'data_quality':{'h4':{'contiguous':20,'unverified_intervals':0},'day':{'contiguous':20,'unverified_intervals':0}}}
        self.assertEqual(dormant_watch(r)['status'],'dormant_base_watch')
        r['data_quality']['h4']['api_error']='timeout'
        self.assertEqual(dormant_watch(r)['status'],'unconfirmed')
        self.assertEqual(dormant_watch({})['status'],'unconfirmed')

    def test_fluent_family_and_late_move(self):
        from surge.shadow_quality import dormant_watch
        r={'timeframes':{'h4':{'obv_trend20':.4573,'wyckoff':{'spring_reclaim':True}},
             'day':{'rvol20':2.72,'bb_prior_width_percentile':.075,'macd_hist':.1},
             'h1':{'return_1':.01}},
             'data_quality':{n:{'contiguous':20,'unverified_intervals':0,'no_trade_intervals':2} for n in ('h4','day','h1','m15')}}
        a=dormant_watch(r)
        self.assertIn('fluent_accumulation_recovery',a['families'])
        self.assertNotIn('pod_drought_base',a['families'])
        self.assertEqual(a['known_no_trade_frames'],['h1','m15'])
        r['timeframes']['h1']['return_1']=.0907
        self.assertEqual(dormant_watch(r)['status'],'already_moved')
        r['data_quality']['day']['unverified_intervals']=1
        self.assertEqual(dormant_watch(r)['families'],[])
    def test_short_history_not_verified_listing(self):
        from surge.shadow_quality import dormant_watch
        r={'data_quality':{'day':{'observed':30,'contiguous':30,'unverified_intervals':170}}}
        a=dormant_watch(r)
        self.assertTrue(a['short_history_proxy'])
        self.assertFalse(a['coverage_checked'])
        self.assertEqual(a['status'],'unconfirmed')

    def test_trade_event_context(self):
        from surge.shadow_quality import trade_event_context
        from surge.market import Frame
        from types import SimpleNamespace
        frame=Frame('test',60,900);end=60*900
        bars=[SimpleNamespace(t=i*900,close=100+i/10,low=99+i/10,high=101+i/10,volume=10,value=1000+i) for i in range(60) if i not in (3,8,17,28,36,59)]
        q={'no_trade_intervals':6,'unverified_intervals':0,'observed':54}
        a=trade_event_context(bars,q,frame,end)
        self.assertEqual(a['status'],'research_trade_event_context')
        self.assertEqual(a['observed'],54)
        self.assertGreater(a['last_trade_candle_age_seconds'],900)
        self.assertIsNotNone(a['oscillators']['macd_hist'])
        q['unverified_intervals']=1
        self.assertEqual(trade_event_context(bars,q,frame,end)['status'],'not_verified_gap_context')

    def test_pod_short_daily_suffix(self):
        from surge.shadow_quality import dormant_watch
        row={'timeframes':{'h4':{'rvol20':.05685,'bb_prior_width_percentile':.175},
            'day':{'rvol20':.286,'obv_trend20':.46148,'macd_hist':3.4679,'bb_prior_width_percentile':.128}},
            'data_quality':{'h4':{'contiguous':200,'observed':200,'unverified_intervals':0},
            'day':{'contiguous':60,'observed':60,'unverified_intervals':140}}}
        result=dormant_watch(row)
        self.assertEqual(result['verified_indicator_suffix_only'],['day'])
        self.assertFalse(result['coverage_checked'])
        self.assertTrue(result['short_history_proxy'])
        self.assertIn('fluent_accumulation_recovery',result['families'])
        row['aggregate_mismatches']=[{'parent':'day','child':'h4'}]
        self.assertNotIn('fluent_accumulation_recovery',dormant_watch(row)['families'])

    def test_known_no_trade_is_not_api_failure(self):
        from surge.shadow_quality import coverage_details
        from surge.market import iso
        a=self.row('KRW-A');b=self.row('KRW-B',False)
        b['data_quality']['h1'].update(expected=200,observed=199,no_trade_intervals=1,unverified_intervals=0,recent_no_trade_utc=[iso(3600)])
        d=coverage_details([a,b],7200)
        self.assertEqual(d['known_latest_hour_count'],2)
        self.assertEqual(d['fresh_h1_count'],1)
        self.assertFalse(recovery_needed({'market_count':2,'fresh_h1_count':1},100,d))
        self.assertTrue(recovery_needed({'market_count':2,'fresh_h1_count':1},4500,d))
        b['aggregate_mismatches']=[{'parent':'h1','child':'m15'}]
        self.assertEqual(coverage_details([a,b],7200)['unknown_latest_hour_count'],1)
        b['data_quality']['h1']['api_error']='timeout'
        self.assertEqual(coverage_details([a,b],7200)['states']['api_error'],1)
