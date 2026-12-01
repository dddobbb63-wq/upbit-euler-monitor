import unittest
from surge.shadow_receipts import validate,aggregate,MODEL_SHA,NAMES

def sample():
    t=1796112000
    rows=[dict(market='KRW-'+m,baseline=50-i,logistic=.3-i*.01,lightgbm=.3-i*.01,xgboost=.3-i*.01,ensemble=.3-i*.01) for i,m in enumerate('ABC')]
    p={'schema_version':1,'mode':'shadow_prospective_research','status':'ready_for_receipt','target':'4h_5pct','candidate_sha256':MODEL_SHA,
       'source_sha256':'a'*64,'source_reference':'b'*40,'as_of':t,'available_at':t+1800,'inference_completed_at':t+1810,
       'candidate_count':3,'predictions':rows,'rankings':{n:['KRW-A','KRW-B','KRW-C'] for n in NAMES}}
    r={'published_at':t+1820,'artifact_id':1,'artifact_sha256':'c'*64}
    return p,r,t+3600

class ReceiptTests(unittest.TestCase):
    def test_valid(self):
        p,r,now=sample()
        self.assertEqual(validate(p,r,now)[:2],(p['as_of'],r['published_at']))
    def test_stale_or_backdated(self):
        p,r,now=sample()
        r['published_at']=p['as_of']+5401
        with self.assertRaises(ValueError):validate(p,r,now+3600)
        r['published_at']=p['available_at']
        with self.assertRaises(ValueError):validate(p,r,now)
    def test_mismatched_rank_and_model(self):
        p,r,now=sample()
        p['rankings']['ensemble'].reverse()
        with self.assertRaises(ValueError):validate(p,r,now)
        p,r,now=sample();p['candidate_sha256']='d'*64
        with self.assertRaises(ValueError):validate(p,r,now)
    def test_unknown_and_duplicate(self):
        p,r,now=sample()
        a={'as_of':p['as_of'],'artifact_id':1,'published_at':r['published_at'],'rankings':p['rankings'],
           'outcomes':{m:{'status':s} for m,s in zip(p['rankings']['baseline'],('positive','negative','unknown'))}}
        self.assertEqual(aggregate([a])['models']['baseline']['precision_bounds'],[1/3,2/3])
        with self.assertRaises(ValueError):aggregate([a,a])
        a['outcomes']['KRW-A']['status']='pending'
        self.assertIsNone(aggregate([a])['models']['baseline']['precision_bounds'])
