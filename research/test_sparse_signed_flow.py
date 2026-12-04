import unittest
from research.sparse_signed_flow import pool,confirmation,verify,diagnose
from unittest.mock import Mock,patch

def row(state='sparse_ready',failed=(),selected=False):
    return {'state':state,'base_failed':list(failed),
            'reasons':{'original':'selected' if selected else 'base_gate_rejected'}}
def metrics():
    return {'3':{'recent':{'count':10,'turnover_krw':4e6,'buy_krw':3e6,'buy_share':.75,'cvd_krw':2e6},
                 'prior':{'count':10,'buy_krw':1e6},'buy_acceleration':3},
            '5':{'recent':{'buy_share':.6,'cvd_krw':1e6}}}
class SparseSignedFlowTests(unittest.TestCase):
    def test_only_sole_failure_and_fixed_budget(self):
        rows={'Z':row(selected=True),'A':row(failed=['up_closes']),'B':row(failed=['up_closes']),
              'C':row(failed=['up_closes']),'D':row(failed=['up_closes']),
              'E':row(failed=['up_closes','turnover']),'F':row('dense',failed=['up_closes'])}
        self.assertEqual(pool(rows),{'control':['Z'],'rescue':['A','B','C'],'rescue_total':4})
    def test_confirmation_and_small_denominator(self):
        m=metrics();self.assertEqual(confirmation(m),'confirmed')
        m['3']['prior']['buy_krw']=999999
        self.assertEqual(confirmation(m),'insufficient_support')
    def test_five_minute_veto(self):
        m=metrics();m['5']['recent']['cvd_krw']=-1
        self.assertEqual(confirmation(m),'not_confirmed')
        m['5']['recent']['buy_share']=None
        self.assertEqual(confirmation(m),'insufficient_support')
    def test_missing_tape_not_negative(self):
        self.assertEqual(verify({'status':'parent_missing'}, {},'A',36000,36100),
                         {'status':'parent_missing','confirmation':None})
    def test_halted_client_never_collects(self):
        client=Mock();client.halted=429;client.calls=0
        collect=Mock()
        with patch('research.sparse_signed_flow.decisions',return_value={'A':row(failed=['up_closes'])}):
            r=diagnose({}, {'cutoff':36000},36100,client,collect,lambda:36200)
        collect.assert_not_called()
        self.assertEqual(r['rows']['A']['status'],'venue_halted')
        self.assertFalse(r['rows']['A']['diagnostic_rescue'])
if __name__=='__main__':unittest.main()
