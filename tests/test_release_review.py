import unittest

from surge.release_review import review


def sample(mode='archived', sources=None, net=-.002):
    ranking = dict(true_positives=7, false_positives=23,
                   labelled_signals=30, unlabelled_signals=3,
                   precision=7/30, mean_net_return=net)
    return {'archived': {
        'mode': mode, 'status': 'point_in_time',
        'end_utc': '2026-12-03T00:00:00+00:00',
        'publication_sources': {'git_push': 25} if sources is None else sources,
        'holdout_observed_hours': 11,
        'splits': {'holdout': {'targets': {'4h_5pct': {
            'forecast_comparison': {'rankings': {'objective_rank': ranking},
                                    'precision_delta_95pct_day_bootstrap': [.01, .1]},
            'baseline': {'threshold_alerts': {'true_positives': 1, 'false_positives': 1}},
        }}}},
    }}


class ReleaseReviewTest(unittest.TestCase):
    def test_negative_return_despite_positive_precision_delta(self):
        r = review(sample())
        self.assertEqual(r['status'], 'research_only')
        self.assertFalse(r['real_money_ready'])
        self.assertEqual(r['objective_top3']['unlabelled_signals'], 3)
        self.assertEqual(r['threshold_alerts']['true_positives'], 1)
        self.assertIn('positive_cost_adjusted_return_not_shown', r['reasons'])
        self.assertNotIn('superiority_over_baseline_not_shown', r['reasons'])

    def test_exploratory_or_artifact_result_does_not_qualify(self):
        r = review(sample('retrospective', {'git_push': 1, 'artifact': 30}, .05))
        self.assertIn('not_production_only', r['reasons'])
        self.assertIn('insufficient_or_unverified_archived_evidence', r['reasons'])
        self.assertFalse(r['real_money_ready'])

    def test_even_good_historical_metrics_require_same_revision_forward_validation(self):
        r = review(sample(net=.05))
        self.assertEqual(r['reasons'], ['same_revision_forward_validation_required'])
        self.assertFalse(r['real_money_ready'])

    def test_missing_and_nonfinite_metrics_do_not_become_zero(self):
        r = review(sample(net=float('nan')))
        self.assertIsNone(r['objective_top3']['mean_net_return'])
        r = review({'archived': None})
        self.assertIsNone(r['holdout_observed_hours'])
        self.assertIsNone(r['objective_top3']['true_positives'])
        self.assertFalse(r['real_money_ready'])
