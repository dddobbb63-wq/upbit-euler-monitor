import unittest
from surge.filter_outcomes import aggregate,rates,recall_bounds

def cohort():
    return {'artifact_id':1,'as_of':3600,'published_at':3700,
            'counts':{'positive':2,'negative':3,'unknown':5},
            'failure_stages':{'excluded_before_ranking':{'positive':2,'negative':2,'unknown':5},
                              'selected_by_any':{'negative':1}},
            'filter_outcomes':{'liquidity:low':{'positive':1,'negative':1,'unknown':4},
                               'chase:already_moved':{'positive':1,'negative':2,'unknown':1}},
            'exclusion_outcomes':{'not_live_eligible':{'positive':2,'negative':2,'unknown':5}},
            'candidate_expansion':{'status_outcomes':{'liquidity_risk':{'positive':1,'negative':1,'unknown':4}}}}

class FilterTests(unittest.TestCase):
    def test_unknown_bounds(self):
        r=aggregate([cohort()])['groups']['filter']['liquidity:low']
        self.assertEqual(r['known_event_rate'],.5)
        self.assertEqual(r['event_rate_bounds'],[1/6,5/6])
        self.assertEqual(r['label_coverage'],1/3)
        self.assertEqual(r['sample_gate'],'insufficient')
        self.assertFalse(r['promotion_allowed'])

    def test_overlap_not_added_to_universe(self):
        r=aggregate([cohort()])
        self.assertEqual(r['cohorts'],1)
        self.assertEqual(r['groups']['stage']['excluded_before_ranking']['total'],9)
        self.assertEqual(r['groups']['expansion']['liquidity_risk']['total'],6)

    def test_invalid_or_duplicate(self):
        c=cohort()
        with self.assertRaises(ValueError):aggregate([c,c])
        c['failure_stages']['selected_by_any']['negative']=2
        with self.assertRaises(ValueError):aggregate([c])

    def test_no_labels_not_zero(self):
        self.assertIsNone(rates({},0)['event_rate_bounds'])
        self.assertIsNone(rates({'unknown':10},1)['known_event_rate'])
        self.assertEqual(rates({'unknown':10},1)['event_rate_bounds'],[0,1])

    def test_stage_diagnostics(self):
        d=aggregate([cohort()])['stage_diagnostics']
        self.assertEqual(d['known_positive_excluded_fraction'],1)
        self.assertEqual(d['ranking_retention_bounds'],[0,0])
        self.assertEqual(d['union_selection_recall_bounds'],[0,0])
        self.assertEqual(d['unknown_label_priority'],['excluded_before_ranking'])
        self.assertFalse(d['promotion_allowed'])

    def test_recall_unknown_bounds(self):
        self.assertEqual(recall_bounds({'positive':2,'unknown':3},
                                       {'positive':4,'unknown':5}),[2/11,5/9])
        self.assertIsNone(recall_bounds({},{}))
        self.assertEqual(recall_bounds({'unknown':2},{}),[1,1])
        self.assertEqual(recall_bounds({}, {'unknown':2}),[0,0])

    def test_invalid_stage(self):
        c=cohort()
        c['failure_stages']['unexpected']=c['failure_stages'].pop('selected_by_any')
        with self.assertRaises(ValueError):aggregate([c])

if __name__=='__main__':unittest.main()
