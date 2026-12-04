import unittest
from unittest.mock import Mock
from research.sparse_pool_audit import metrics,assess
from research.sparse_receipts import maturity

def pred():
    return {'cutoff':36000,'markets':['A','B','C','D','E','F'],
            'states':{'A':'sparse_ready','B':'sparse_ready','C':'sparse_ready',
                      'D':'dense','E':'unreconciled','F':'sparse_ready'},
            'rankings':{'original':['A','B','C'],'persistence':['A','B'],'joint':['A']}}
def out(p):
    return {'positive':p,'net_return':.04 if p is True else -.01 if p is False else None,
            'status':'hit' if p is True else 'no_hit' if p is False else 'entry_missing'}
def outcomes():
    return dict(zip('ABCDEF',[out(True),out(False),out(True),out(True),out(None),out(False)]))
class SparsePoolTests(unittest.TestCase):
    def test_scope_denominators(self):
        r=metrics(pred(),outcomes())['models']['joint']
        self.assertEqual(r['whole_frozen_pool']['false_negative'],2)
        self.assertAlmostEqual(r['whole_frozen_pool']['known_recall'],1/3)
        self.assertEqual(r['whole_frozen_pool']['recall_bounds'],[.25,1/3])
        self.assertEqual(r['sparse_ready_pool']['known_recall'],.5)
        self.assertEqual(r['original_candidate_pool']['known_recall'],.5)
    def test_missing_unselected_is_not_failure(self):
        r=metrics(pred(),outcomes())['models']['original']['whole_frozen_pool']
        self.assertEqual(r['unknown_unselected'],1)
        self.assertEqual(r['false_negative'],1)
        self.assertEqual(r['true_negative'],1)
    def test_pending_no_market_access(self):
        p=pred();r={'prediction':p,'run':1,'receipt':{'published_at':36120}}
        grade=Mock()
        self.assertEqual(assess(r,maturity(36120)-1,Mock(),grade)['status'],'pending')
        grade.assert_not_called()
    def test_full_pool_even_if_all_abstain(self):
        p=pred();p['rankings']={k:[] for k in p['rankings']}
        r={'prediction':p,'run':1,'receipt':{'published_at':36120}}
        grade=Mock(return_value={'outcomes':outcomes()})
        x=assess(r,maturity(36120),Mock(),grade)
        self.assertEqual(set(grade.call_args.args[0]['rankings']['original']),set(p['markets']))
        self.assertEqual(p['rankings']['original'],[])
        self.assertEqual(x['metrics']['models']['joint']['whole_frozen_pool']['false_negative'],3)
    def test_invalid_pool_and_model(self):
        p=pred();o=outcomes();del o['F']
        with self.assertRaises(ValueError):metrics(p,o)
        p['rankings']['joint']=['D']
        with self.assertRaises(ValueError):metrics(p,outcomes())
    def test_no_positive_denominator(self):
        p=pred();r=metrics(p,{m:out(False) for m in p['markets']})
        self.assertIsNone(r['models']['joint']['whole_frozen_pool']['known_recall'])
        self.assertIsNone(r['models']['joint']['whole_frozen_pool']['recall_bounds'])
if __name__=='__main__':unittest.main()
