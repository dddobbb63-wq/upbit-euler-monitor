import unittest
from surge.candidate_expansion import classify, select_before_labels, evaluate

def row(m='KRW-UP2'):
    q={n:{'contiguous':50,'observed':50,'unverified_intervals':0,'no_trade_intervals':0}
       for n in ('h1','m15','h4','day')}
    q['m15']['no_trade_intervals']=5
    q['m15']['contiguous']=2
    return {'market':m,'trade_warning':False,'score':35,'signal_eligible':False,
            'filters':{'liquidity':'pass','chase':'pass','reliability':'insufficient'},
            'last_closed_price':50,'price':50.5,'trade_flow':{'status':'verified','buy_value_share':.62},
            'data_quality':q,'trade_event_research':{'m15':{'status':'research_trade_event_context','observed':50}},
            'timeframes':{'day':{'rvol20':.2,'bb_prior_width_percentile':.1,'obv_trend20':.3},
                          'h4':{'bb_prior_width_percentile':.1,'macd_hist':1},
                          'h1':{'return_1':.01,'cmf':.1},'m15':{}}}

class ExpansionTests(unittest.TestCase):
    def test_verified_gap_research_only(self):
        r=classify(row())
        self.assertEqual(r['status'],'additional_research_watch')
        self.assertIn('verified_gap_buy_pressure',r['families'])
        self.assertTrue(r['research_only'])
    def test_unknown_gap_not_expanded(self):
        r=row();r['data_quality']['m15']['unverified_intervals']=1
        self.assertEqual(classify(r)['status'],'data_unknown')
        r=row();r['trade_event_research']={}
        self.assertEqual(classify(r)['status'],'data_unknown')
    def test_hard_risks(self):
        r=row();r['filters']['liquidity']='low'
        self.assertEqual(classify(r)['status'],'liquidity_risk')
        r=row();r['filters']['chase']='already_moved'
        self.assertEqual(classify(r)['status'],'late_only')
        r=row();r['trade_warning']=True
        self.assertEqual(classify(r)['status'],'blocked')
        r=row();r['trade_flow']['buy_value_share']=.2
        self.assertEqual(classify(r)['status'],'blocked')
    def test_budget_and_original_pool(self):
        rows=[row('KRW-'+m) for m in ('A','B','C','D','E')]
        plan=select_before_labels(rows,{'predictions':[{'market':'KRW-A'}]})
        self.assertEqual(plan['picks'],['KRW-B','KRW-C','KRW-D'])
        out=evaluate(plan,{'KRW-A':'negative','KRW-B':'positive','KRW-C':'unknown','KRW-D':'negative'},['KRW-A'])
        self.assertEqual(out['additional_known_hits'],1)
        self.assertEqual(out['precision_bounds'],[1/3,2/3])
        self.assertFalse(out['promotion_allowed'])
if __name__=='__main__':unittest.main()
