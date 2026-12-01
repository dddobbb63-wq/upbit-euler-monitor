import unittest
from surge.shadow import inputs,spec_for,DATASET_SHA,TRAIN_END,DAY,TARGET

def row(m,eligible=True):
    return {'market':m,'as_of_utc':'2026-12-01T08:00:00+00:00',
        'available_at_utc':'2026-12-01T08:30:00+00:00',
        'signal_eligible':eligible,'score':50,'risk_penalty':2,
        'data_quality':{f:{'unverified_intervals':0,'contiguous':50,'api_error':None} for f in ('m15','h1','h4','day')},
        'timeframes':{}}

class ShadowTests(unittest.TestCase):
    def test_common_cohort(self):
        a=[row('KRW-BTC'),row('KRW-A'),row('KRW-B',False),row('KRW-EUL')]
        t,available,good,excluded=inputs(a,{'risk_penalty':(0.,1.)})
        self.assertEqual([r[0] for r in good],['KRW-A'])
        self.assertEqual(excluded,{'KRW-B':'not_live_eligible'})
        a[0]['data_quality']['h1']['unverified_intervals']=1
        self.assertEqual(inputs(a,{'risk_penalty':(0.,1.)})[2],[])
    def test_mixed_cohort_rejected(self):
        a=[row('KRW-BTC'),row('KRW-A')]
        a[1]['available_at_utc']='2026-12-01T08:31:00+00:00'
        with self.assertRaises(ValueError):inputs(a,{'risk_penalty':(0.,1.)})
    def test_frozen_feature_order(self):
        c={'schema_version':1,'mode':'frozen_shadow_research_only','target':TARGET,
            'dataset_sha256':DATASET_SHA,'train_end_exclusive':TRAIN_END-DAY,
            'feature_order':['risk_penalty'],'spec':{'risk_penalty':[0,1]}}
        self.assertEqual(spec_for(c),{'risk_penalty':[0,1]})
        c['spec']['risk_penalty'][1]=0
        with self.assertRaises(ValueError):spec_for(c)
