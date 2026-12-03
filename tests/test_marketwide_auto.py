import unittest
from urllib.error import HTTPError
from surge.marketwide_auto import trusted,trigger_allowed,unique,LabelBudget,MAX_LABEL_CALLS,COLLECTOR
from surge.cross_venue import iso

def run():
    return {'head_branch':'main','event':'schedule','path':COLLECTOR,'conclusion':'success',
            'repository':{'id':1},'head_repository':{'id':1}}

def scan():
    return [{'name':'scan','conclusion':'success','completed_at':iso(1000),
             'steps':[{'name':'Collect and score Surge','conclusion':'success'},
                      {'name':'Publish fresh Surge report','conclusion':'success'}]}]

class AutomaticReceiptTests(unittest.TestCase):
    def test_trigger(self):
        self.assertTrue(trigger_allowed(run(),scan(),1,'main',1100))
        self.assertFalse(trigger_allowed(run(),scan(),1,'main',2300))
        self.assertFalse(trigger_allowed(run(),[],1,'main',1100))
        r=run();r['event']='pull_request'
        self.assertFalse(trigger_allowed(r,scan(),1,'main',1100))
        r=run();r['head_repository']['id']=2
        self.assertFalse(trigger_allowed(r,scan(),1,'main',1100))
        j=scan();j[0]['steps'][1]['conclusion']='skipped'
        self.assertFalse(trigger_allowed(run(),j,1,'main',1100))
    def test_earliest_receipt(self):
        def row(t,p,a):return {'prediction':{'cutoff':t},'publication':p,'receipt':{'artifact_id':a}}
        x=unique([row(10,20,3),row(10,15,2),row(10,15,1),row(30,35,4)])
        self.assertEqual([r['receipt']['artifact_id'] for r in x],[1,4])
    def test_global_label_halt(self):
        calls=[]
        def fetch(*a):
            calls.append(a)
            raise HTTPError('https://example.com',429,'limit',{},None)
        b=LabelBudget(fetch)
        with self.assertRaises(HTTPError):b('upbit','KRW-X',0,300)
        with self.assertRaises(OSError):b('upbit','KRW-Y',0,300)
        self.assertEqual((b.calls,b.halted,len(calls)),(1,429,1))
    def test_global_label_budget(self):
        b=LabelBudget(lambda *a:{})
        for _ in range(MAX_LABEL_CALLS):b('upbit','KRW-X',0,300)
        with self.assertRaises(OSError):b('upbit','KRW-X',0,300)
        self.assertEqual(b.calls,MAX_LABEL_CALLS)

if __name__=='__main__':unittest.main()
