import unittest
from surge.realtime_trades import sparse_screen
from surge.realtime_universe_joint import verification_plan
from surge.realtime_rotation import metrics
from surge.realtime_cohort import aggregate
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open
from surge.realtime_rotation import HORIZON
class AuditTests(unittest.TestCase):
    def test_sparse_observed_only(self):
        r=sparse_screen({120000:(4e6,3e6,12,9,1)},180000,3)
        self.assertEqual(r['observed_minutes'],1)
        self.assertFalse(r['complete'])
        self.assertEqual(r['cvd_krw'],2e6)
        self.assertNotIn('research_flag',r)
    def test_sparse_lane_and_budget(self):
        names=['KRW-'+str(i) for i in range(12)]
        rows=[{'market':m,'windows':{}} for m in names]
        rows[-1]['sparse_screen']={'3':{'observed_minutes':1,'turnover_krw':4e6,'buy_share':.75,'cvd_krw':2e6,'trade_count':12}}
        book={'rows':[{'market':m} for m in names]}
        r=verification_plan({'rows':rows},book,{m:{'trade_events':0} for m in names},8,0)
        self.assertEqual(r['sparse_markets'],[names[-1]])
        self.assertEqual(len(set(r['selected'])),8)
    def test_signed_evaluation_common_support(self):
        p={'mode':'test','rows':{'KRW-A':{'flow':True,'joint':True,'combined':None,'signed_binance_joint':True,'status':'joint_research_watch'},
               'KRW-B':{'flow':True,'joint':True,'combined':None,'signed_binance_joint':None,'status':'joint_research_watch'}}}
        o={'KRW-A':{'status':'positive','exit':1200},'KRW-B':{'status':'negative'}}
        m=metrics(p,o,600)
        self.assertEqual(m['signed_support'],1)
        self.assertEqual(m['matched_signed_binance']['positive'],1)
        self.assertEqual(m['matched_joint_signed']['n'],1)
        e=next_open(600,300)
        g={'publication':600,'entry':e,'end':e+HORIZON,'prediction_sha256':digest(p),'outcomes':o,'metrics':m}
        a=aggregate([{'artifact_id':1,'prediction':p,'grade':g}])
        self.assertEqual(a['totals']['matched_signed_binance']['positive'],1)
        self.assertFalse(a['sample_gate_met'])
if __name__=='__main__':unittest.main()
