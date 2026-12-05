import unittest
from surge.operational_health import diagnose,ts

T=ts('2026-12-01T08:00:00Z')
REPORT={'as_of_utc':'2026-12-01T08:00:00Z','available_at_utc':'2026-12-01T08:25:00Z','market_count':301,'fresh_h1_count':299}
RUN={'event':'schedule','created_at':'2026-12-01T08:20:00Z','status':'completed','conclusion':'success','jobs':[{'name':'scan','steps':[{'name':'Collect and score Surge','conclusion':'success'},{'name':'Publish fresh Surge report','conclusion':'success'}]}]}
class OperationalHealthTests(unittest.TestCase):
    def test_healthy(self):
        self.assertEqual(diagnose(REPORT,[RUN],T+3000)['status'],'healthy')
    def test_stale_and_absent_schedule(self):
        r=diagnose(REPORT,[],T+10000)
        self.assertIn('stale_report',r['findings'])
        self.assertIn('scheduled_run_absent_or_delayed',r['findings'])
    def test_successful_step_not_proof_of_new_report(self):
        r=diagnose(REPORT,[RUN],T+6000)
        self.assertIn('stale_despite_successful_publish_step',r['findings'])
    def test_failure_and_bad_chronology(self):
        r=diagnose(REPORT,[dict(RUN,conclusion='failure')],T+6000)
        self.assertIn('latest_run_unsuccessful',r['findings'])
        with self.assertRaises(ValueError):diagnose(REPORT,[],T)
    def test_publish_skipped(self):
        r=diagnose(REPORT,[dict(RUN,jobs=[{'name':'scan','steps':[{'name':'Collect and score Surge','conclusion':'success'}]}])],T+3000)
        self.assertIn('publication_not_confirmed',r['findings'])

    def test_stale_during_active_run_is_not_healthy(self):
        run=dict(RUN,status='in_progress',conclusion=None,created_at='2026-12-01T09:50:00Z',run_started_at='2026-12-01T09:51:00Z')
        r=diagnose(REPORT,[run],T+6720)
        self.assertEqual(r['status'],'degraded')
        self.assertFalse(r['report_fresh'])
        self.assertEqual(r['collector_timing']['queue_age_seconds'],60)
        self.assertEqual(r['collector_timing']['active_runtime_seconds'],60)
        self.assertIn('run_in_progress',r['findings'])
    def test_active_timeout_separate_from_schedule_age(self):
        run=dict(RUN,status='in_progress',conclusion=None,run_started_at='2026-12-01T08:21:00Z')
        r=diagnose(REPORT,[run],T+2700)
        self.assertIn('run_overdue',r['findings'])
        self.assertTrue(r['report_fresh'])
    def test_invalid_run_chronology(self):
        with self.assertRaises(ValueError):
            diagnose(REPORT,[dict(RUN,run_started_at='2026-12-01T08:19:00Z')],T+3000)
