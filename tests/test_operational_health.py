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
