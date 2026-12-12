import copy
import unittest
from surge.setup_trigger_risk import score,plan,evaluate,aggregate

def row(m='KRW-A',buy=.7,base=50):
    return {'market':m,'signal_eligible':True,'trade_warning':False,'market_alerts':[],
            'filters':dict.fromkeys(('liquidity','chase','reliability','market_warning'),'pass'),
            'as_of_utc':'2026-12-12T00:00:00+00:00',
            'forecast':{'version':2,'surge_4h':base},
            'data_quality':{n:{'contiguous':45,'unverified_intervals':0} for n in ('h1','h4','m15')},
            'timeframes':{'h1':{'bb_prior_width_percentile':.2,'rvol20':2,'return_1':.01,'cmf':.1,'rsi':55},
                          'h4':{'bb_prior_width_percentile':.2,'btc_relative_strength':.02},
                          'm15':{'rvol20':3,'return_1':.01}},
            'trade_flow':{'status':'verified','buy_value_share':buy,'cvd_krw':100 if buy>=.5 else -100,
                          'trade_count':50,'start_utc':'2026-12-11T23:00:00+00:00','end_utc':'2026-12-12T00:00:00+00:00'}}

class SetupTriggerRiskTests(unittest.TestCase):
    def test_selling_raises_risk(self):
        a=score(row());b=score(row(buy=.25))
        self.assertEqual(a['setup'],b['setup'])
        self.assertGreater(a['trigger'],b['trigger'])
        self.assertLess(a['risk'],b['risk'])
        self.assertGreater(a['combined'],b['combined'])
        self.assertFalse(a['promotion_allowed'])

    def test_missing_stale_or_conflicting_flow(self):
        for key,value in [('status','missing'),('end_utc','2026-12-11T23:00:00+00:00'),
                          ('cvd_krw',-1),('trade_count',5),('buy_value_share',float('nan'))]:
            r=row();r['trade_flow'][key]=value
            self.assertIsNone(score(r))
        r=row();r['data_quality']['m15']['unverified_intervals']=1
        self.assertIsNone(score(r))

    def test_warning_and_stable_excluded(self):
        self.assertIsNone(score(row('KRW-USDT')))
        r=row();r['market_alerts']=['DEPOSIT_AMOUNT_SOARING']
        self.assertIsNone(score(r))
        r=row();r['signal_eligible']=False
        self.assertIsNone(score(r))

    def test_equal_budget_and_unknown(self):
        rows=plan([row('KRW-A',.25,99),row('KRW-B',.7,10),row('KRW-C',.7,20),
                   row('KRW-D',.7,30),row('KRW-USDT')])
        labels={'KRW-A':'negative','KRW-B':'positive','KRW-C':'unknown','KRW-D':'negative','KRW-USDT':'unknown'}
        r=evaluate(rows,labels,{'KRW-A':-.1,'KRW-B':.1,'KRW-D':-.01})
        self.assertEqual(r['hypothesis']['n'],r['baseline']['n'])
        self.assertEqual(r['feature_ready'],4)
        self.assertEqual(r['paired_hit_delta_bounds'],[1,1])
        a=aggregate([{'as_of':0,'setup_trigger_risk':r}])
        self.assertEqual(a['paired_precision_delta_bounds'],[1/3,1/3])
        self.assertEqual(a['sample_gate'],'insufficient')
        self.assertFalse(a['promotion_allowed'])

    def test_empty_and_duplicate(self):
        self.assertIsNone(aggregate([])['hypothesis_precision_bounds'])
        with self.assertRaises(ValueError):plan([row(),row()])
        with self.assertRaises(ValueError):evaluate(plan([row()]),{},{})

if __name__=='__main__':unittest.main()
