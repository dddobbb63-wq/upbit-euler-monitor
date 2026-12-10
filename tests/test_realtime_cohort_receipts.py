import unittest
from copy import deepcopy
from surge.realtime_cohort_receipts import canonical,validate_pair,trusted
from surge.realtime_cohort import compare
from surge.realtime_universe_intent import MODE,WORKFLOW
from surge.realtime_rotation import HORIZON,metrics
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open

def pair(aid=1,pub=21600):
    p={'mode':MODE,'rows':{'KRW-A':{'flow':True,'joint':True,'combined':None,'status':'joint_research_watch'}}}
    o={'KRW-A':{'status':'positive','exit':next_open(pub,300)+300,'net_return':.04}}
    e=next_open(pub,300)
    return {'source_run':123,'artifact_id':aid,'prediction':p,'grade':{'publication':pub,'entry':e,'end':e+HORIZON,
        'prediction_sha256':digest(p),'outcomes':o,'metrics':metrics(p,o,pub)}}

class ReceiptTests(unittest.TestCase):
    def test_canonical_conflicts(self):
        a=pair()
        self.assertEqual(canonical([a,deepcopy(a)]),[a])
        with self.assertRaises(ValueError):canonical([a,pair(2,21900)])
        b=deepcopy(a);b['source_run']=999
        with self.assertRaises(ValueError):canonical([a,b])
    def test_grade_receipt_maturity_and_source(self):
        a=pair();pub=a['grade']['publication'];cohort={'status':'graded','slot':pub//21600}
        source=(a['prediction'],pub,a['artifact_id']);created=a['grade']['end']+60
        self.assertEqual(validate_pair(a,cohort,created,created-90,source,created),a)
        with self.assertRaises(ValueError):validate_pair(a,cohort,created-1,created-90,source,created)
        with self.assertRaises(ValueError):validate_pair(a,cohort,created,created-90,(source[0],pub,999),created)
        bad=deepcopy(a);bad['grade']['metrics']={}
        with self.assertRaises(ValueError):validate_pair(bad,cohort,created,created-90,source,created)
    def test_trusted_default_branch(self):
        r={'conclusion':'success','event':'schedule','run_attempt':1,'head_branch':'main','repository':{'id':1},
           'head_repository':{'id':1},'path':WORKFLOW}
        self.assertTrue(trusted(r,1,'main'))
        for k,v in [('event','workflow_dispatch'),('run_attempt',2),('head_branch','other'),('head_repository',{'id':2})]:
            self.assertFalse(trusted(dict(r,**{k:v}),1,'main'))
    def test_full_gate_and_missing_returns(self):
        pairs=[]
        for i in range(31):
            rows={};out={}
            for j in range(20):
                m='KRW-X'+str(j);keep=j<10
                rows[m]={'flow':True,'joint':keep}
                out[m]={'status':'positive' if keep else 'negative','net_return':.03 if keep else -.02}
            pairs.append({'prediction':{'rows':rows},'grade':{'publication':i*86400,'outcomes':out}})
        r=compare(pairs,'flow','joint')
        self.assertTrue(r['research_gate_met'])
        self.assertFalse(r['promotion_allowed'])
        del pairs[-1]['grade']['outcomes']['KRW-X0']['net_return']
        self.assertFalse(compare(pairs,'flow','joint')['research_gate_met'])
    def test_support_loss_blocks_apparent_improvement(self):
        a=pair()
        rows=a['prediction']['rows'];out=a['grade']['outcomes']
        rows['KRW-B']={'flow':True,'joint':None,'combined':None}
        out['KRW-B']={'status':'positive'}
        r=compare([a],'flow','joint')
        self.assertEqual(r['baseline_signal_support_fraction'],.5)
        self.assertEqual(r['full_baseline_conservative_hit_retention'],.5)
        self.assertFalse(r['checks']['baseline_signal_support_80pct'])
        self.assertFalse(r['checks']['full_baseline_hit_retention_80pct'])
    def test_external_priority_prefers_known_and_plan_order(self):
        from surge.realtime_universe_intent import external_priority
        r={'verification_plan':{'selected':['KRW-Z','KRW-A','KRW-B','KRW-C']},
           'rows':[{'market':m,'status':s,'joint_research_watch':j,'baseline_flow_watch':f}
                   for m,s,j,f in [('KRW-Z','flow_unknown',False,False),
                     ('KRW-A','flow_not_confirmed',False,False),('KRW-B','joint_research_watch',True,True),
                     ('KRW-C','flow_not_confirmed',False,False)]]}
        self.assertEqual(external_priority(r),['KRW-B','KRW-A','KRW-C','KRW-Z'])
    def test_empty_gate(self):
        self.assertFalse(compare([],'flow','joint')['research_gate_met'])
if __name__=='__main__':unittest.main()
