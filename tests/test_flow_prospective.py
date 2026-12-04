import unittest
from unittest.mock import patch
from surge.flow_prospective import candidates,rank,predict,validate,verify_trade
from surge.cross_venue import iso

def row(asset,score,gate=None):
    return {'asset':asset,'score':score,'accepted':{'close_040':True},'flow_gate':gate}

class FlowProspectiveTests(unittest.TestCase):
    def test_fixed_top_four(self):
        p={'status':'ready','rows':[row(str(i),i) for i in range(6)]}
        self.assertEqual([r['asset'] for r in candidates(p)],['5','4','3','2'])
        p['status']='partial'
        self.assertEqual(candidates(p),[])
    def test_common_support_and_abstention(self):
        rows=[row('A',100,'unavailable'),row('B',90,'not_confirmed'),
              row('C',80,'positive_confirmation'),row('D',99,'insufficient_support')]
        self.assertEqual(rank(rows),{'candle_common':['B'],'flow_confirmed':['C']})
        self.assertEqual(rank(rows[:2]),{'candle_common':['B'],'flow_confirmed':[]})
        self.assertEqual(rank(rows[:1]),{'candle_common':[],'flow_confirmed':[]})
    def test_no_candidates_and_receipt(self):
        s={'market':{},'candle_generated_at':310,'microstructure':{}}
        with patch('surge.flow_prospective.candle_predict',return_value={'status':'ready','rows':[],'cutoff':300,'ready_count':4}):
            p=predict(s,320)
            self.assertEqual(p['status'],'no_candidates')
            self.assertEqual(validate(s,p,{'published_at':330},340),330)
            with self.assertRaises(ValueError):validate(s,p,{'published_at':901},1000)
            p['rankings']['flow_confirmed']=['X']
            with self.assertRaises(ValueError):validate(s,p,{'published_at':330},340)
    def test_wrong_universe_and_future_trade(self):
        s={'market':{},'candle_generated_at':310,'microstructure':{}}
        with patch('surge.flow_prospective.candle_predict',return_value={'status':'ready','rows':[row('X',1)],'cutoff':300,'ready_count':1}):
            with self.assertRaises(ValueError):predict(s,320)
        with self.assertRaises(ValueError):verify_trade('X',{'status':'verified','received_at_utc':iso(400)}, {},300,320)
    def test_missing_trade_unknown(self):
        self.assertEqual(verify_trade('X',{'status':'page_budget_or_boundary_unknown'},{},300,320),('unavailable',None))
if __name__=='__main__':unittest.main()
