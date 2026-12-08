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

    def test_generation_target_separate_from_staleness(self):
        report=dict(REPORT,available_at_utc='2026-12-01T09:01:00Z')
        r=diagnose(report,[RUN],T+3900)
        self.assertFalse(r['report_timing']['within_30m_generation_target'])
        self.assertEqual(r['report_timing']['generation_lag_seconds'],3660)
        self.assertEqual(r['report_timing']['report_age_since_generation_seconds'],240)
        self.assertTrue(r['report_fresh'])

    def test_known_no_trade_not_missing_coverage(self):
        report=dict(REPORT,fresh_h1_count=270)
        details={'market_count':301,'fresh_h1_count':270,'known_latest_hour_count':300}
        r=diagnose(report,[RUN],T+3000,details)
        self.assertIn('low_trading_activity',r['findings'])
        self.assertNotIn('low_candle_coverage',r['findings'])
        self.assertEqual(r['fresh_h1_count'],270)
        details['known_latest_hour_count']=280
        self.assertIn('low_candle_coverage',diagnose(report,[RUN],T+3000,details)['findings'])
        details['known_latest_hour_count']=302
        with self.assertRaises(ValueError):diagnose(report,[RUN],T+3000,details)

    def test_coverage_classifies_inactivity_and_unknown_separately(self):
        from surge.shadow_quality import coverage_details
        from surge.market import iso
        q=dict(contiguous=0,expected=3,observed=2,no_trade_intervals=1,
               unverified_intervals=0,recent_no_trade_utc=[iso(T-3600)])
        def row(m, quality):
            return dict(market='KRW-'+m,data_quality={'h1':quality})
        rows=[row('A',dict(contiguous=1)),row('B',q),
              row('C',dict(q,unverified_intervals=1)),
              row('D',dict(q,api_error='429')),
              dict(row('E',q),aggregate_mismatches=[{'parent':'h1'}])]
        d=coverage_details(rows,T)
        self.assertEqual(d['known_latest_hour_count'],2)
        self.assertEqual(d['fresh_h1_count'],1)
        self.assertEqual(d['known_no_trade_count'],1)
        self.assertEqual(d['unknown_latest_hour_count'],3)
        self.assertEqual(d['nonfresh_markets']['KRW-D'],'api_error')
