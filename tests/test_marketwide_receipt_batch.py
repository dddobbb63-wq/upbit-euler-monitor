import unittest
from unittest.mock import Mock
from surge.marketwide_receipt_batch import evaluate_one,aggregate,HORIZON

def record(selected=True):
    return {'run':1,'receipt':{'artifact_id':1},'publication':1000,
            'prediction':{'cutoff':900,'ready_count':10,'eligible_count':20,
                          'rankings':{'baseline':[],'close_040':['KRW-X'] if selected else []}}}

class BatchTests(unittest.TestCase):
    def test_pending_never_fetches(self):
        fn=Mock(side_effect=AssertionError('premature outcome fetch'))
        row=evaluate_one(record(),1000+HORIZON,fn)
        self.assertEqual(row['status'],'pending')
        self.assertEqual(aggregate([row])['models']['close_040']['selected'],0)
        fn.assert_not_called()
    def test_no_selection_never_fetches(self):
        fn=Mock(side_effect=AssertionError('empty outcome fetch'))
        row=evaluate_one(record(False),1000+HORIZON+60,fn)
        self.assertEqual(row['status'],'mature_no_selection')
        self.assertIsNone(aggregate([row])['models']['baseline']['known_precision'])
        fn.assert_not_called()
    def test_unknown_stays_unknown(self):
        empty={'selected':0,'positive':0,'negative':0,'unknown':0,'precision_bounds':None}
        unknown={'selected':1,'positive':0,'negative':0,'unknown':1,'precision_bounds':[0,1]}
        fn=Mock(return_value={'groups':{'baseline':empty,'close_040':unknown},'outcomes':{'KRW-X':{'status':'unknown'}}})
        row=evaluate_one(record(),1000+HORIZON+60,fn)
        m=aggregate([row])['models']['close_040']
        self.assertEqual(m['unknown'],1)
        self.assertEqual(m['precision_bounds'],[0,1])
        self.assertIsNone(m['known_precision'])
        with self.assertRaises(ValueError):aggregate([row,row])
if __name__=='__main__':unittest.main()
