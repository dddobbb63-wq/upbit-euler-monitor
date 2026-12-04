import unittest

from surge.flow_comparison import compare, evaluate_intent, MODE

T = 1_800_000


def make(cutoff=T, artifact=1, same=False, unknown=False):
    pub = cutoff + 1
    return dict(mode=MODE, cutoff=cutoff, publication=pub,
                receipt=dict(artifact_id=artifact,published_at=pub),
                candidate_pool_size=3, verified_pool=['A','B'],
                rankings={'domestic_common':['A'], 'flow_common':['A' if same else 'B']},
                outcomes={'A':{'status':'negative','net_return':-.02},
                          'B':{'status':'unknown'} if unknown else {'status':'positive','net_return':.047}})


class FlowComparisonTest(unittest.TestCase):
    def test_matched_outcomes_and_missed_opportunities(self):
        out = compare([make()])
        self.assertEqual(out['verified_flow_observations'],2)
        self.assertEqual(out['candidate_observations'],3)
        self.assertEqual(out['arms']['domestic_common']['known_missed_in_verified_pool'],1)
        self.assertEqual(out['arms']['flow_common']['hits'],1)
        self.assertAlmostEqual(out['net_return_delta_paired'], .067)
        self.assertEqual(out['evidence_status'],'insufficient')
        self.assertIsNone(out['precision_delta_interval'])

    def test_unknown_changed_not_zero_and_identical_cancels(self):
        out = compare([make(unknown=True),make(T+300,2,same=True,unknown=True)])
        self.assertEqual(out['unknown_changed'],1)
        self.assertEqual(out['rank_unchanged'],1)
        self.assertEqual(out['paired_coverage'],.5)
        self.assertEqual(out['arms']['flow_common']['unknown'],1)
        self.assertFalse(out['promotion_allowed'])

    def test_duplicate_receipt_pool_or_fabricated_status_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            compare([make(), make(T+300)])
        a = make()
        a['outcomes']['C'] = {'status':'negative','net_return':0.}
        with self.assertRaisesRegex(ValueError,'coverage'):
            compare([a])
        a = make()
        a['outcomes']['B']['net_return'] = float('nan')
        with self.assertRaisesRegex(ValueError,'outcome'):
            compare([a])

    def test_labels_unpicked_verified_candidates_but_not_missing_flow(self):
        pred = dict(cutoff=T,source_sha256='local-fixture',rows=[
            {'asset':'A','flow_bonus':0}, {'asset':'B','flow_bonus':5}, {'asset':'C','flow_bonus':None},
            {'asset':'D','flow_bonus':2}],
            rankings={'domestic_common':['A'],'flow_common':['B']})
        def assess(p,pub,now,market_for):
            self.assertEqual(p['rankings']['verified_pool'],['A','B','D'])
            self.assertEqual(p['rankings']['domestic_common'],['A'])
            return {'outcomes':{a:{'status':'unknown'} for a in ('A','B','D')}}
        out = evaluate_intent(pred,T+1,T+15000,assessor=assess)
        self.assertEqual(out['candidate_pool_size'],4)
        self.assertEqual(set(out['outcomes']),{'A','B','D'})

    def test_intervals_need_days_and_rank_changes(self):
        rows = [make(T+86400*(i//3)+300*(i%3),i+1) for i in range(30)]
        result = compare(rows)
        self.assertEqual(result['precision_delta_interval'],[1.,1.])
        self.assertFalse(result['promotion_allowed'])
        self.assertIsNone(compare(rows[:-1])['precision_delta_interval'])
