import copy
from datetime import datetime, timezone
import unittest
from surge.gpt_handoff import build, attach_evidence, TARGETS

T=1796936400
def ts(t): return datetime.fromtimestamp(t,timezone.utc).isoformat()
def report():
    r={'market':'KRW-CAP','score':61.64,'signal':True,'signal_eligible':True}
    return {'schema_version':'2.1','as_of_utc':ts(T),'market_observed_utc':ts(T+60),
            'available_at_utc':ts(T+120),'market_count':100,'fresh_h1_count':96,
            'signal_count':1,'signals':[r],'top_eligible':[r],
            'ticker_error':None,'api_errors':{},
            'forecast_watch':{'rankings':{k:[{'market':'KRW-USDT','score':90},
               {'market':'KRW-CAP','score':61.64},{'market':'KRW-TRUST','score':50}] for k in TARGETS}}}
REF='a'*40

class HandoffTest(unittest.TestCase):
    def test_ready_preserves_rank_and_signal(self):
        h=build(report(),T+180,REF)
        self.assertEqual(h['status'],'model_ready')
        self.assertEqual(h['current_signal_count'],1)
        self.assertEqual(h['watch_rankings']['surge_4h'][0]['source_rank'],2)
        self.assertEqual(h['watch_rankings']['surge_4h'][0]['score'],61.64)
        self.assertEqual(h['excluded_from_altcoin_display']['surge_4h'],['KRW-USDT'])

    def test_next_hour_and_coverage_fail_closed(self):
        r=report(); r['fresh_h1_count']=94
        h=build(r,T+3601,REF)
        self.assertEqual(h['status'],'hold')
        self.assertIsNone(h['current_signal_count'])
        self.assertEqual(h['signals'],[])
        self.assertEqual(h['watch_rankings'],{})
        self.assertIn('not_current_hour',h['hold_reasons'])
        self.assertIn('fresh_h1_coverage_below_95pct',h['hold_reasons'])

    def test_unverified_publication_and_api_failure(self):
        r=report(); r['ticker_error']='timeout'; r['api_errors']={'KRW-X':{'m15':'DNS'}}
        h=build(r,T+180)
        self.assertEqual(set(h['hold_reasons']),{'ticker_error','api_errors_present','publication_ref_unverified'})

    def test_invalid_chronology_and_signal_count(self):
        r=report()
        with self.assertRaises(ValueError): build(r,T+10,REF)
        r['signal_count']=0
        with self.assertRaises(ValueError): build(r,T+180,REF)

    def test_evidence_never_reorders_or_promotes(self):
        h=build(report(),T+180,REF)
        good={'source':'binance','market':'KRW-CAP','instrument':'CAPUSDT',
              'observed_at_utc':ts(T+150),'url':'https://example.com','observation':'context'}
        bad={**good,'source':'etherscan'}
        original=copy.deepcopy(h)
        result=attach_evidence(h,[good,bad],T+180)
        self.assertEqual(result['watch_rankings'],original['watch_rankings'])
        self.assertEqual(result['signals'],original['signals'])
        self.assertEqual(result['external_evidence']['items'][0]['verification'],'externally_supplied_unverified')
        self.assertEqual(len(result['external_evidence']['rejected']),1)

    def test_zero_signals_is_distinct_from_hold(self):
        r=report();r['signals']=[];r['signal_count']=0
        self.assertEqual(build(r,T+180,REF)['current_signal_count'],0)
        self.assertIsNone(build(r,T+3601,REF)['current_signal_count'])

if __name__=='__main__': unittest.main()
