import unittest
from research.sparse_miss_attribution import decisions,attribute
from research.test_sparse_forward import snapshot,T
from research.sparse_forward import predict

def row(reason,base=(),screens=()):
    return {'reasons':dict.fromkeys(('original','persistence','joint'),reason),
            'base_failed':list(base),'screen_failed':list(screens)}
class SparseAttributionTests(unittest.TestCase):
    def test_reproduce_frozen_selection(self):
        s=snapshot();p=predict(s,T+100);r=decisions(s,p)['KRW-TEST']
        self.assertEqual(r['reasons']['original'],'selected')
        self.assertEqual(r['reasons']['persistence'],'selected')
        self.assertEqual(r['base_failed'],[])
        p['rankings']['original']=[]
        with self.assertRaises(ValueError):decisions(s,p)
    def test_pending_is_not_miss(self):
        r=attribute({'A':row('base_gate_rejected',['turnover'])})['original']
        self.assertEqual(r['outcomes_by_reason']['pending'],{'base_gate_rejected':1})
        self.assertEqual(r['known_missed_gate_counts'],{})
    def test_missed_gates_and_overlap(self):
        rows={'A':row('base_gate_rejected',['turnover','close_location']),
              'B':row('base_gate_rejected',['turnover']),
              'C':row('source_unreconciled'),
              'D':row('selected'),'E':row('joint_rejected',screens=['response','coverage']),
              'F':row('base_gate_rejected',['turnover'])}
        out={m:{'positive':v} for m,v in zip(rows,[True,True,True,True,True,None])}
        r=attribute(rows,out)['joint']
        self.assertEqual(r['known_missed_gate_counts']['turnover'],2)
        self.assertEqual(r['known_missed_sole_gate'],{'turnover':1})
        self.assertEqual(r['outcomes_by_reason']['positive']['source_unreconciled'],1)
        self.assertEqual(r['outcomes_by_reason']['unknown'],{'base_gate_rejected':1})
        self.assertEqual(r['known_missed_gate_counts']['response'],1)
    def test_outcome_universe(self):
        with self.assertRaises(ValueError):attribute({'A':row('selected')},{})
if __name__=='__main__':unittest.main()
