import unittest
from surge.realtime_external_signed import signed_metrics
from surge.realtime_universe_smoke import InventorySink
from surge.realtime_cohort import aggregate
from surge.realtime_rotation import metrics,HORIZON
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open

class HardeningTests(unittest.TestCase):
    def test_signed_quote(self):
        rows=[]
        for i in range(24):
            t=i*300000;recent=i>=21;q=300 if recent else 100
            rows.append([t,'100','102','99','101','10',t+299999,str(q),10,'5',str(q*.7 if recent else q*.5),'0'])
        f=signed_metrics(rows,'BTC',7200)
        self.assertTrue(f['research_flag'])
        rows[-1][10]='400'
        with self.assertRaises(ValueError):signed_metrics(rows,'BTC',7200)
    def test_inventory_observed_not_assumed(self):
        s=InventorySink({'KRW-A','KRW-B'})
        s.write('{"type":"trade","trade":["KRW-A"]}')
        s.write('{"type":"book","book":{"market":"KRW-A"}}')
        r=s.summary({'rows':[{'market':'KRW-A'},{'market':'KRW-B'}],'event_count':2,'termination':'duration_limit'})
        self.assertEqual(r['states'],{'both_observed':1,'unobserved':1})
        self.assertFalse(r['complete_trade_coverage_proven'])
    def pair(self,aid,pub):
        p={'rows':{'KRW-A':{'flow':True,'joint':True,'combined':None,'status':'joint_research_watch'}}}
        e=next_open(pub,300);o={'KRW-A':{'status':'positive','exit':e+300}}
        return {'artifact_id':aid,'prediction':p,'grade':{'publication':pub,'entry':e,'end':e+HORIZON,
                'prediction_sha256':digest(p),'outcomes':o,'metrics':metrics(p,o,pub)}}
    def test_overlap_and_no_promotion(self):
        r=aggregate([self.pair(1,600),self.pair(2,900),self.pair(3,18000)])
        self.assertEqual(r['accepted'],2)
        self.assertEqual(r['overlap_excluded'],[2])
        self.assertFalse(r['sample_gate_met'])
        self.assertFalse(r['promotion_allowed'])
    def test_duplicate_and_tamper(self):
        x=self.pair(1,600)
        with self.assertRaises(ValueError):aggregate([x,x])
        x['grade']['prediction_sha256']='bad'
        with self.assertRaises(ValueError):aggregate([x])
if __name__=='__main__':unittest.main()
