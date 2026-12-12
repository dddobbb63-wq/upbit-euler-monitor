import unittest
from unittest.mock import patch
import os,json,tempfile
from pathlib import Path
from surge.operational_recovery import authorized_issue, REQUEST_TITLE
from surge.operational_recovery import decide,dispatch,report_age,MAX_AGE,COOLDOWN,ts

class RecoveryTests(unittest.TestCase):
    def test_fresh_active_and_cooldown(self):
        self.assertEqual(decide(MAX_AGE,False,None),'fresh_enough')
        self.assertEqual(decide(MAX_AGE+1,True,None),'collector_active')
        self.assertEqual(decide(MAX_AGE+1,False,COOLDOWN-1),'cooldown')
        self.assertEqual(decide(MAX_AGE+1,False,COOLDOWN),'dispatch_recovery')
    def test_schedule_grace_does_not_block_for_an_hour(self):
        from surge.operational_recovery import SCHEDULE_GRACE
        self.assertEqual(decide(MAX_AGE+1,False,None,True,SCHEDULE_GRACE-1),'scheduled_grace')
        self.assertEqual(decide(MAX_AGE+1,False,None,True,SCHEDULE_GRACE),'dispatch_recovery')
        self.assertEqual(decide(MAX_AGE+1,False,COOLDOWN-1,True,SCHEDULE_GRACE),'cooldown')
        self.assertEqual(decide(MAX_AGE+1,True,None,True,SCHEDULE_GRACE),'collector_active')
        self.assertEqual(decide(100,False,None,False,SCHEDULE_GRACE),'fresh_enough')
    def test_early_or_low_coverage_recovery(self):
        self.assertEqual(decide(100,False,None,True),'dispatch_recovery')
        self.assertEqual(decide(100,True,None,True),'collector_active')
        self.assertEqual(decide(100,False,COOLDOWN-1,True),'cooldown')
    def test_guard_rejects_future_or_invalid_time(self):
        report={'as_of_utc':'2026-12-01T08:00:00Z','available_at_utc':'2026-12-01T08:30:00Z'}
        now=ts('2026-12-01T10:00:00Z')
        self.assertEqual(report_age(report,now),7200)
        with self.assertRaises(ValueError):report_age(report,now-7200)
    @patch('surge.operational_recovery.subprocess.run')
    def test_pr_never_dispatches(self,run):
        result={'decision':'dispatch_recovery','branch':'main','dispatch_requested':False}
        with patch.dict(os.environ,{'GITHUB_REF':'refs/pull/1/merge','GITHUB_EVENT_NAME':'pull_request'}):
            with self.assertRaises(ValueError):dispatch('a/b',result)
        run.assert_not_called()
    @patch('surge.operational_recovery.subprocess.run')
    def test_dispatch_once_and_no_backtest(self,run):
        result={'decision':'dispatch_recovery','branch':'main','dispatch_requested':False}
        with patch.dict(os.environ,{'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'schedule'}):
            dispatch('a/b',result)
        run.assert_called_once()
        self.assertEqual(json.loads(run.call_args.kwargs['input']),{'ref':'main','inputs':{'recovery_scan':'true','backtest_markets':''}})
        self.assertTrue(result['dispatch_requested'])
        run.reset_mock()
        dispatch('a/b',{'decision':'cooldown'})
        run.assert_not_called()

class IssueRefreshTests(unittest.TestCase):
    def event(self):
        user={'id':7,'type':'User'}
        return {'action':'opened','repository':{'full_name':'a/b','owner':user},
                'sender':user.copy(),'issue':{'user':user.copy(),'title':REQUEST_TITLE}}
    def test_only_owner_exact_new_issue(self):
        self.assertTrue(authorized_issue(self.event(),'a/b'))
        for key,value in [('action','edited'),('sender',{'id':8,'type':'User'}),
                          ('sender',{'id':7,'type':'Bot'})]:
            e=self.event();e[key]=value
            self.assertFalse(authorized_issue(e,'a/b'))
        e=self.event();e['issue']['title']+=' extra'
        self.assertFalse(authorized_issue(e,'a/b'))
        self.assertFalse(authorized_issue(self.event(),'other/repo'))
        self.assertFalse(authorized_issue({},'a/b'))

    @patch('surge.operational_recovery.subprocess.run')
    def test_owner_dispatch_and_reject_untrusted(self,run):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'event.json'
            p.write_text(json.dumps(self.event()))
            env={'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'issues','GITHUB_EVENT_PATH':str(p)}
            with patch.dict(os.environ,env):
                result={'decision':'dispatch_recovery','branch':'main','dispatch_requested':False}
                dispatch('a/b',result)
                self.assertTrue(result['dispatch_requested'])
                run.assert_called_once()
                run.reset_mock()
                dispatch('a/b',{'decision':'collector_active'})
                e=self.event();e['sender']['id']=8;p.write_text(json.dumps(e))
                with self.assertRaises(ValueError):dispatch('a/b',result)
                run.assert_not_called()

class RolloverRecoveryTests(unittest.TestCase):
    def fixture(self):
        report={'as_of_utc':'2026-12-12T00:00:00Z',
                'available_at_utc':'2026-12-12T01:01:02Z'}
        run={'event':'workflow_dispatch','status':'completed','conclusion':'success',
             'created_at':'2026-12-12T00:55:36Z','run_started_at':'2026-12-12T00:55:51Z',
             'updated_at':'2026-12-12T01:06:00Z'}
        jobs=[{'name':'scan','steps':[{'name':'Publish fresh Surge report','conclusion':'success',
                                        'completed_at':'2026-12-12T01:01:10Z'}]}]
        return report,run,jobs

    def test_previous_hour_success_can_waive_after_grace(self):
        from surge.operational_recovery import rollover_candidate,published_report_matches_run
        r,run,jobs=self.fixture()
        self.assertFalse(rollover_candidate(r,ts('2026-12-12T01:10:00Z'),run))
        self.assertTrue(rollover_candidate(r,ts('2026-12-12T01:10:36Z'),run))
        self.assertTrue(published_report_matches_run(r,run,jobs))

    def test_failed_active_same_hour_and_unrelated_report_never_waive(self):
        from surge.operational_recovery import rollover_candidate
        r,run,_=self.fixture();now=ts('2026-12-12T01:15:00Z')
        for patch_values in ({'conclusion':'failure'},{'status':'in_progress'},
                             {'event':'schedule'},{'created_at':'2026-12-12T01:01:00Z'},
                             {'run_started_at':'2026-12-12T01:03:00Z'}):
            self.assertFalse(rollover_candidate(r,now,{**run,**patch_values}))
        self.assertFalse(rollover_candidate({**r,'as_of_utc':'2026-12-11T23:00:00Z'},now,run))
        self.assertFalse(rollover_candidate(r,ts('2026-12-12T02:15:00Z'),run))

    def test_publication_must_be_verified(self):
        from surge.operational_recovery import published_report_matches_run
        r,run,jobs=self.fixture()
        self.assertFalse(published_report_matches_run(r,run,[]))
        jobs[0]['steps'][0]['conclusion']='skipped'
        self.assertFalse(published_report_matches_run(r,run,jobs))
        jobs[0]['steps'][0].update(conclusion='success',completed_at='2026-12-12T00:59:00Z')
        self.assertFalse(published_report_matches_run(r,run,jobs))
