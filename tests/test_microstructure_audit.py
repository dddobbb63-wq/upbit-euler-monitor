import unittest
from surge.microstructure_audit import flow_gate,replay
from surge.microstructure_research import MARKETS,trade_metrics,book,book_change

def metric():
    return {'recent':{'count':15,'turnover_krw':5e6,'buy_share':.8,'cvd_krw':3e6},
            'prior':{'count':12,'buy_krw':1e6},'buy_acceleration':4}

class MicroAuditTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(flow_gate(metric()),'positive_confirmation')
    def test_low_base_unknown(self):
        for key,val in [('buy_krw',999999),('count',9)]:
            m=metric();m['prior'][key]=val
            self.assertEqual(flow_gate(m),'insufficient_support')
        m=metric();m['buy_acceleration']=None
        self.assertEqual(flow_gate(m),'insufficient_support')
    def test_negative_and_zero(self):
        m=metric();m['recent']['buy_share']=.59
        self.assertEqual(flow_gate(m),'not_confirmed')
        m=metric();m['recent']['cvd_krw']=0
        self.assertEqual(flow_gate(m),'not_confirmed')
    def test_missing_sources_remain_missing(self):
        s={'mode':'microstructure_diagnostic_research_only','cutoff_utc':'1970-01-01T00:10:00+00:00',
           'rows':{m:{'trades':{'status':'unavailable'},'book':{'status':'unavailable'}} for m in MARKETS}}
        r=replay(s,601)
        self.assertEqual(r['matched_components'],0)
        self.assertTrue(all(x['flow_gate'] is None for x in r['rows'].values()))
        with self.assertRaises(ValueError):replay(s,599)
if __name__=='__main__':unittest.main()
