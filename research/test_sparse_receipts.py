import unittest
from unittest.mock import Mock
from research.sparse_receipts import evaluate_one,aggregate,unique,maturity
from research.sparse_label_audit import summarize

def record(selected=True,cutoff=36000,pub=36427,aid=1):
    return {'run':1,'receipt':{'artifact_id':aid,'published_at':pub},
            'prediction':{'cutoff':cutoff,'counts':{'sparse_ready':1},
                          'rankings':{'original':['KRW-X'] if selected else [],
                                      'persistence':['KRW-X'] if selected else [],'joint':[]}}}

class SparseReceiptTests(unittest.TestCase):
    def test_pending_at_four_hours_until_parent_closes(self):
        r=record();pub=r['receipt']['published_at'];fn=Mock(side_effect=AssertionError('premature'))
        self.assertEqual(maturity(pub),54060)
        row=evaluate_one(r,pub+14400,None,fn)
        self.assertEqual(row['status'],'pending')
        self.assertEqual(aggregate([row])['models']['original']['selected'],0)
        fn.assert_not_called()
    def test_empty_mature_is_abstention(self):
        r=record(False);fn=Mock(side_effect=AssertionError('empty'))
        row=evaluate_one(r,maturity(r['receipt']['published_at']),None,fn)
        self.assertEqual(row['status'],'mature_no_selection')
        self.assertIsNone(aggregate([row])['models']['joint']['known_precision'])
        fn.assert_not_called()
    def test_shared_unknown_not_miss(self):
        r=record();o={'positive':None,'net_return':None,'status':'entry_missing'}
        fn=Mock(return_value={'outcomes':{'KRW-X':o},'groups':{'original':summarize([o]),
                       'persistence':summarize([o]),'joint':summarize([])}})
        row=evaluate_one(r,maturity(r['receipt']['published_at']),None,fn)
        result=aggregate([row])
        self.assertEqual(result['models']['persistence']['unknown'],1)
        self.assertEqual(result['models']['persistence']['negative'],0)
        self.assertEqual(row['shared_persistence'],['KRW-X'])
        with self.assertRaises(ValueError):aggregate([row,row])
    def test_earliest_before_outcomes(self):
        r=record();s=record(pub=36426,aid=2)
        self.assertEqual(unique([r,s]),[s])
        with self.assertRaises(ValueError):unique([r,r])
if __name__=='__main__':unittest.main()
