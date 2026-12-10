import unittest
from unittest.mock import patch
import os,json
from surge.operational_recovery import decide,dispatch,report_age,MAX_AGE,COOLDOWN,ts

class RecoveryTests(unittest.TestCase):
    def test_fresh_active_and_cooldown(self):
        self.assertEqual(decide(MAX_AGE,False,None),'fresh_enough')
        self.assertEqual(decide(MAX_AGE+1,True,None),'collector_active')
        self.assertEqual(decide(MAX_AGE+1,False,COOLDOWN-1),'cooldown')
        self.assertEqual(decide(MAX_AGE+1,False,COOLDOWN),'dispatch_recovery')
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

    def test_known_no_trade_never_suppresses_age_recovery(self):
        from surge.shadow_quality import recovery_needed
        r={'market_count':304,'fresh_h1_count':277}
        d={**r,'known_latest_hour_count':304}
        self.assertFalse(recovery_needed(r,100,d))
        self.assertTrue(recovery_needed(r,4500,d))
        with self.assertRaises(ValueError):recovery_needed(r,100,dict(d,market_count=305))
