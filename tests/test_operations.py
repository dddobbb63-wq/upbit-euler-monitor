import unittest,tempfile,json
from pathlib import Path
from datetime import datetime,timezone
from surge.operations import assess_report,assess_runs,assess_cross_artifacts,build
T=1800000000
def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()
def report(kind='surge',age=20,coverage=98):
    r={'as_of_utc':iso(T-age*60),'market_count':100,'api_errors':{}}
    if kind=='surge':r.update(schema_version='2.1',available_at_utc=iso(T-60),fresh_h1_count=coverage,ticker_error=None)
    else:r.update(mode='live_api',finished_at_utc=iso(T-60),h1_count=coverage)
    return r
def run(status='completed',conclusion='success',age=10):
    return {'id':1,'status':status,'conclusion':conclusion,'event':'schedule','created_at':iso(T-age*60),'head_branch':'main'}
class HealthTests(unittest.TestCase):
    def test_healthy(self):
        r,e=assess_report(report(),'surge',T);self.assertEqual(e,[]);self.assertTrue(r['freshness_ok'])
    def test_stale_cutoff_not_completion(self):
        r,e=assess_report(report(age=100),'surge',T);self.assertFalse(r['freshness_ok']);self.assertEqual(e[0]['severity'],'warning')
        self.assertEqual(assess_report(report(age=181),'surge',T)[1][0]['severity'],'critical')
    def test_missing_and_invalid(self):
        for r in (None,{},report(coverage=101),dict(report(),available_at_utc=iso(T+61))):
            self.assertEqual(assess_report(r,'surge',T)[1][0]['severity'],'critical')
    def test_coverage(self):
        self.assertEqual(assess_report(report(coverage=49),'surge',T)[1][0]['severity'],'critical')
        self.assertEqual(assess_report(report(coverage=70),'surge',T)[1][0]['severity'],'warning')
    def test_legacy_mode(self):
        self.assertEqual(assess_report(report('legacy'),'legacy',T)[1],[])
        self.assertTrue(assess_report(dict(report('legacy'),mode='csv'),'legacy',T)[1])
    def test_run_fail_and_delay(self):
        self.assertEqual(assess_runs([run(conclusion='failure')],'upbit',T)[1][0]['code'],'upbit_run_failed')
        self.assertEqual(assess_runs([run(age=181)],'upbit',T)[1][0]['severity'],'critical')
        self.assertEqual(assess_runs([run('in_progress',None,50)],'upbit',T)[1][0]['code'],'upbit_run_stuck')
    def test_no_run_and_receipt(self):
        self.assertTrue(assess_runs([],'cross',T)[1])
        self.assertTrue(assess_cross_artifacts([],T)[1])
        a={'name':'cross-publication-receipt-1-1','expired':False,'created_at':iso(T-60),'id':2}
        self.assertEqual(assess_cross_artifacts([a],T)[1],[])
        self.assertTrue(assess_cross_artifacts([dict(a,expired=True)],T)[1])
    def test_production_branch_and_missing_source(self):
        class Fake:
            def get(self,path):
                if '/artifacts?' in path:return {'artifacts':[{'name':'cross-publication-receipt-1-1','expired':False,'created_at':iso(T-60),'id':2}]}
                return {'workflow_runs':[dict(run(),head_branch='test'),run()]}
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'latest.json').write_text(json.dumps(report('legacy')))
            (root/'surge_latest.json').write_text(json.dumps(report()))
            self.assertEqual(build(Fake(),root,'main',T)['status'],'healthy')
            (root/'surge_latest.json').unlink()
            self.assertEqual(build(Fake(),root,'main',T)['status'],'critical')
if __name__=='__main__':unittest.main()
