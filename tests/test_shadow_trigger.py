import unittest
from unittest.mock import patch
from surge.shadow_trigger import parent_ok,decide,dispatch
from surge.market import utc
T=utc('2026-12-01T08:00:00Z').timestamp()
REPORT={'as_of_utc':'2026-12-01T08:00:00Z','available_at_utc':'2026-12-01T08:25:00Z'}
PARENT={'id':1,'event':'schedule','status':'completed','conclusion':'success','head_branch':'main',
        'repository':{'id':3},'head_repository':{'id':3},'path':'.github/workflows/collect.yml'}
JOBS=[{'name':'scan','conclusion':'success','steps':[
    {'name':'Collect and score Surge','conclusion':'success','started_at':'2026-12-01T08:20:00Z'},
    {'name':'Publish fresh Surge report','conclusion':'success','completed_at':'2026-12-01T08:25:01Z'}]}]
class TriggerTests(unittest.TestCase):
    def test_parent_only_production(self):
        self.assertTrue(parent_ok(PARENT,'main',3))
        self.assertFalse(parent_ok(dict(PARENT,event='pull_request'),'main',3))
        self.assertFalse(parent_ok(dict(PARENT,head_repository={'id':4}),'main',3))
    def test_freshness_and_active(self):
        self.assertEqual(decide(REPORT,PARENT,JOBS,False,T+1600),'dispatch_shadow')
        self.assertEqual(decide(REPORT,PARENT,JOBS,True,T+1600),'shadow_active')
        self.assertEqual(decide(REPORT,PARENT,JOBS,False,T+5400),'stale_or_insufficient_headroom')
    def test_no_publication_or_wrong_snapshot(self):
        self.assertEqual(decide(REPORT,PARENT,[],False,T+1600),'scan_not_confirmed')
        self.assertEqual(decide(dict(REPORT,available_at_utc='2026-12-01T08:26:00Z'),PARENT,JOBS,False,T+1600),'snapshot_not_from_parent')
    @patch('surge.shadow_trigger.subprocess.run')
    def test_no_pr_dispatch(self,run):
        with patch.dict('os.environ',{'GITHUB_EVENT_NAME':'pull_request','GITHUB_REF':'refs/heads/main'}):
            with self.assertRaises(ValueError):dispatch('a/b',{'decision':'dispatch_shadow','branch':'main','parent_run_id':1},{'workflow_run':PARENT})
        run.assert_not_called()
    @patch('surge.shadow_trigger.subprocess.run')
    def test_single_request(self,run):
        d={'decision':'dispatch_shadow','branch':'main','parent_run_id':1}
        with patch.dict('os.environ',{'GITHUB_EVENT_NAME':'workflow_run','GITHUB_REF':'refs/heads/main'}):
            dispatch('a/b',d,{'workflow_run':PARENT})
        run.assert_called_once()
        self.assertTrue(d['dispatch_requested'])
