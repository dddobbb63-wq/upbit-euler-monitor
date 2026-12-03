import unittest

from flow_validation import validate_model, BASE, FLOW

def report(**kw):
    d=dict(evidence_status='exploratory_comparison',precision_delta_interval=[.05,.3],
           net_return_delta_interval=[.001,.02],
           arms={BASE:{'known_missed_in_verified_pool':35,'mean_net_return':-.02},
                 FLOW:{'known_missed_in_verified_pool':5,'mean_net_return':.03}})
    d.update(kw)
    return d

def row(day,changed=True,flow_ret=.047,base_ret=-.01,unknown=False):
    return dict(verified_pool=['A','B'],publication=day*86400+600,
                rankings={BASE:['A'],FLOW:['B' if changed else 'A']},
                outcomes={'A':{'status':'negative','net_return':base_ret},
                          'B':{'status':'unknown'} if unknown else {'status':'positive','net_return':flow_ret}})

class FlowValidationTest(unittest.TestCase):
    def setUp(self):
        self.sample=[row(i) for i in range(10) for _ in range(3)]

    def test_uninformative_unchanged_cannot_advance(self):
        r=validate_model([row(i,changed=False) for i in range(30)],report())
        self.assertEqual(r['completed_changed_pairs'],0)
        self.assertEqual(r['status'],'insufficient_sample')

    def test_research_only_even_on_pass(self):
        r=validate_model(self.sample,report())
        self.assertEqual(r['status'],'candidate_for_prospective_paper_holdout')
        self.assertFalse(r['promotion_allowed'])

    def test_nonpositive_net_or_uncertain_lift_blocks(self):
        d=report(net_return_delta_interval=[0.,.01])
        d['arms'][FLOW]['mean_net_return']=-.005
        reasons=validate_model(self.sample,d)['reasons']
        self.assertIn('net_lift_not_distinguishable_from_zero',reasons)
        self.assertIn('flow_model_net_return_not_positive',reasons)

    def test_unknown_not_negative(self):
        r=validate_model(self.sample+[row(10,unknown=True)],report())
        self.assertEqual(r['completed_changed_pairs'],30)
        self.assertEqual(r['unknown_changed_pairs'],1)
        self.assertEqual(r['status'],'insufficient_sample')

    def test_one_day_driving_net_benefit_blocks(self):
        x=[row(i, flow_ret=.01, base_ret=.015) for i in range(9) for _ in range(3)]
        for r in x:
            r['outcomes']['B']['status']='negative'
        x.extend(row(10, flow_ret=.047, base_ret=-.03) for _ in range(3))
        self.assertIn('not_robust_to_removing_one_day',validate_model(x,report())['reasons'])
