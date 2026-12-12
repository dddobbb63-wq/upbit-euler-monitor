import unittest
from surge.v3_forward import freeze,verify
from test_setup_trigger_risk import row

class V3ForwardTests(unittest.TestCase):
    def test_equal_budget_and_replay(self):
        source=[row('KRW-A',.25,99),row('KRW-B',.7,10),row('KRW-C',.7,20),row('KRW-D',.7,30)]
        p=freeze(source)
        self.assertEqual(p['proposed'],['KRW-B','KRW-C','KRW-D'])
        self.assertEqual(p['baseline'],['KRW-A','KRW-D','KRW-C'])
        self.assertTrue(verify(list(reversed(source)),{'v3_forward':p}))
        self.assertFalse(p['promotion_allowed'])

    def test_old_receipts_and_small_pool(self):
        source=[row()]
        self.assertFalse(verify(source,{}))
        self.assertFalse(verify(source,{'v3_forward':freeze(source)}))

    def test_modified_score_or_source_rejected(self):
        source=[row('KRW-A'),row('KRW-B'),row('KRW-C')]
        p=freeze(source)
        p['selected_scores']['KRW-A']['combined']+=1
        with self.assertRaises(ValueError):verify(source,{'v3_forward':p})
        p=freeze(source)
        source[0]['trade_flow']['buy_value_share']=.6
        with self.assertRaises(ValueError):verify(source,{'v3_forward':p})

if __name__=='__main__':unittest.main()
