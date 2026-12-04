import unittest
from unittest.mock import patch,Mock
from research.sparse_flow_forward import slot,assemble,validate,assess,capture,ARMS,MODE
from research.sparse_receipts import maturity
T=3*3600
def fixture():
    base={'halted':None}
    p={'cutoff':T,'generated_at':T+100,'status':'ready','rankings':{'original':['KRW-A']},'counts':{}}
    candidates={'control':['KRW-A'],'rescue':['KRW-B','KRW-C'],'rescue_total':3}
    s={'mode':MODE,'base':base,'baseline':p,'tape':{m:{'status':'received','received_at':T+120} for m in ('KRW-A','KRW-B','KRW-C')},'tape_requests':6}
    return s,p,candidates
def evidence(r,s,m,t,now):
    return {'status':'verified','confirmation':'confirmed','distribution_confirmation':m=='KRW-B'} if m!='KRW-C' else {'status':'unverified_tape','confirmation':None}
class SparseFlowForwardTests(unittest.TestCase):
    def test_offset_slot_and_deadline(self):
        self.assertEqual(slot(T+60),T)
        self.assertEqual(slot(T+420),T)
        for n in (T+59,T+421,T+3600+60,T+3*3600+60):self.assertIsNone(slot(n))
    def test_only_verified_rescue_and_preserve_original(self):
        s,p,c=fixture()
        with patch('research.sparse_flow_forward.predict',return_value=p),patch('research.sparse_flow_forward.decisions'),patch('research.sparse_flow_forward.pool',return_value=c),patch('research.sparse_flow_forward.verify',side_effect=evidence):
            r=assemble(s,T+130)
            self.assertEqual(r['rankings'],{'original':['KRW-A'],'flow_rescue':['KRW-A','KRW-B'],'distributed_rescue':['KRW-A','KRW-B']})
            self.assertEqual(r['unprobed_rescue_count'],1)
            self.assertEqual(r['unverified_rescue_count'],1)
            self.assertEqual(validate(s,r,T+140,T+150),T+140)
            with self.assertRaises(ValueError):validate(s,r,T+601,T+610)
            r['rankings']['flow_rescue'].append('KRW-C')
            with self.assertRaises(ValueError):validate(s,r,T+140,T+150)
    def test_tape_chronology(self):
        s,p,c=fixture();s['tape']['KRW-B']['received_at']=T+99
        with patch('research.sparse_flow_forward.predict',return_value=p),patch('research.sparse_flow_forward.decisions'),patch('research.sparse_flow_forward.pool',return_value=c),patch('research.sparse_flow_forward.verify',side_effect=evidence):
            with self.assertRaises(ValueError):assemble(s,T+130)
    def test_no_market_calls_outside_slot(self):
        with patch('research.sparse_flow_forward.collect') as collect:
            with self.assertRaises(ValueError):capture(T,T+421)
            collect.assert_not_called()
    def test_pending_no_grade(self):
        r={'published_at':T+140};g=Mock()
        self.assertEqual(assess({},r,maturity(r['published_at'])-1,Mock(),g)['status'],'pending')
        g.assert_not_called()
    def test_mature_arms_mapping(self):
        p={'rankings':dict(zip(ARMS,(['A'],['A','B'],['A'])))}
        receipt={'published_at':T+140}
        g=Mock(return_value={'groups':{'original':{'selected':1},'persistence':{'selected':2},'joint':{'selected':1}},'outcomes':{}})
        c=Mock();c.calls=4
        r=assess(p,receipt,maturity(receipt['published_at']),c,g)
        self.assertEqual(g.call_args.args[0]['rankings']['persistence'],['A','B'])
        self.assertEqual(r['groups']['flow_rescue']['selected'],2)
        self.assertEqual(r['added_flow'],['B'])
if __name__=='__main__':unittest.main()
