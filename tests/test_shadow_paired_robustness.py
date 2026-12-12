import unittest
from surge.shadow_paired_robustness import compare
from surge.shadow_receipts import NAMES

def cohort(t=0,aid=1,unknown=False):
    base=['KRW-A','KRW-B','KRW-C'];alt=['KRW-A','KRW-B','KRW-D']
    return {'as_of':t,'published_at':t+60,'artifact_id':aid,
            'rankings':{m:base if m=='baseline' else alt for m in NAMES},
            'outcomes':{'KRW-A':{'status':'unknown','net_return':None},
                        'KRW-B':{'status':'positive','net_return':.05},
                        'KRW-C':{'status':'negative','net_return':-.02},
                        'KRW-D':{'status':'unknown' if unknown else 'positive',
                                 'net_return':None if unknown else .06}}}

class PairedRobustnessTests(unittest.TestCase):
    def test_common_unknown_cancels(self):
        r=compare([cohort()])['models']['xgboost']
        self.assertEqual(r['paired_precision_delta_bounds'],[1/3,1/3])
        self.assertAlmostEqual(r['paired_mean_modeled_net_return_delta'],.08/3)
        self.assertEqual(r['changed_picks_per_arm'],1)
        self.assertFalse(r['promotion_allowed'])
        self.assertEqual(r['sample_gate'],'insufficient')

    def test_unknown_differing_pick(self):
        r=compare([cohort(unknown=True)])['models']['ensemble']
        self.assertEqual(r['paired_precision_delta_bounds'],[0,1/3])
        self.assertIsNone(r['paired_mean_modeled_net_return_delta'])
        self.assertEqual(r['paired_return_support'],0)

    def test_day_sensitivity(self):
        r=compare([cohort(),cohort(86400,2,True)])['models']['lightgbm']
        self.assertEqual(r['leave_one_day_out_delta_envelope'],[0,1/3])
        self.assertEqual(r['days_with_positive_lower_bound'],1)

    def test_duplicate_and_invalid_universe(self):
        c=cohort()
        with self.assertRaises(ValueError):compare([c,c])
        c['outcomes'].pop('KRW-D')
        with self.assertRaises(ValueError):compare([c])

    def test_pending_and_empty(self):
        c=cohort();c['outcomes']['KRW-D']['status']='pending'
        r=compare([c])
        self.assertEqual(r['pending_cohorts'],1)
        self.assertIsNone(r['models']['logistic']['paired_precision_delta_bounds'])
        self.assertFalse(compare([])['promotion_allowed'])

if __name__=='__main__':unittest.main()
