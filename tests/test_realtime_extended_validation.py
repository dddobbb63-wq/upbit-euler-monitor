import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from surge.realtime_supervisor import run,MIN_FREE
from surge.realtime_extended_validation import assess
from surge.realtime_rotation import external_flags,VENUES
from surge.realtime_universe_intent import predict
from test_realtime_universe_intent import fixture

class ExtendedTests(unittest.TestCase):
    def test_persistent_failure_latch(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            f=lambda *a,**k:SimpleNamespace(returncode=1)
            self.assertEqual(run(root,3,90,runner=f,sleep=lambda x:None,free=lambda p:MIN_FREE),'failure_limit')
            self.assertEqual(run(root,1,90,runner=lambda *a,**k:self.fail(),free=lambda p:MIN_FREE),'failure_limit')
            self.assertEqual(run(root,1,90,runner=lambda *a,**k:SimpleNamespace(returncode=0),free=lambda p:MIN_FREE,reset_failures=True),'done')
    def test_external_bad_feed_unknown(self):
        e={'cutoff':600,'rows':{'KRW-BTC':{v:{'status':'unmapped'} for v in VENUES}}}
        e['rows']['KRW-BTC']['binance']={'status':'received_signed','received_at':610,'raw':[None]*24}
        self.assertIsNone(external_flags(e,'KRW-BTC',620)['binance'])
    def test_signed_lane_separate(self):
        p=predict(fixture(),613)
        self.assertIsNone(p['rows']['KRW-A']['signed_binance_joint'])
    def ledger_fixture(self):
        r={'mode':'whole_universe_joint_research_v1','status':'diagnostic',
           'trade':{'closed_end_ms':3000000,'first_received_ms':60000,'rows':[{'market':'KRW-A'},{'market':'KRW-B'}]},
           'book':{'termination':'duration_limit','event_count':3,'rows':[{'market':'KRW-A'},{'market':'KRW-B'}]},
           'checked':{'rows':[{'market':'KRW-A','status':'checked','accumulation_research':{}}],'unchecked_markets':['KRW-B']},
           'joint':{'rows':[{'market':'KRW-A','status':'flow_not_confirmed'},{'market':'KRW-B','status':'flow_unknown'}],
                    'counts':{'flow_not_confirmed':1,'flow_unknown':1}},
           'verification_plan':{'selected':['KRW-A']},
           'coverage':{'rows':{'KRW-A':{'trade_events':1,'book_events':1,'state':'both_observed'},
                               'KRW-B':{'trade_events':0,'book_events':1,'state':'book_only'}},
                       'states':{'both_observed':1,'book_only':1},'event_count':3}}
        s={'market_count':2,'observations':dict(r['coverage']['states']),'event_count':3,'rest_checked':1,
           'checked_15m_windows':0,'joint_counts':dict(r['joint']['counts']),'termination':'duration_limit'}
        return r,s
    def test_long_acceptance_requires_actual_15m(self):
        r,s=self.ledger_fixture()
        self.assertFalse(assess(r,s)['passed'])
        r['checked']['rows'][0]['accumulation_research']['15']={'status':'aggregate_checked_research'}
        s['checked_15m_windows']=1
        a=assess(r,s)
        self.assertTrue(a['passed'])
        self.assertFalse(assess(r,s,min_verified=2)['passed'])
        self.assertFalse(assess(r,s,min_known=2)['passed'])
        self.assertTrue(assess(r,s,min_verified=1,min_known=1)['passed'])
        self.assertEqual(a['book_observation_fraction'],1)
        self.assertEqual(a['rest_checked_fraction'],.5)
        self.assertEqual(a['verified_15m_fraction'],.5)
        self.assertEqual(a['unchecked_or_failed_markets'],1)
        self.assertFalse(a['complete_trade_coverage_proven'])
        r['trade']['closed_end_ms']=600000
        self.assertFalse(assess(r,s)['passed'])
    def test_reject_duplicate_inventory(self):
        r,s=self.ledger_fixture();r['trade']['rows'].append({'market':'KRW-A'})
        with self.assertRaises(ValueError):assess(r,s)
    def test_reject_inconsistent_observations(self):
        r,s=self.ledger_fixture();r['coverage']['rows']['KRW-B']['state']='both_observed'
        with self.assertRaises(ValueError):assess(r,s)
        r,s=self.ledger_fixture();s['event_count']=4
        with self.assertRaises(ValueError):assess(r,s)
    def test_reject_rest_partition_and_false_summary(self):
        r,s=self.ledger_fixture();r['checked']['unchecked_markets']=['KRW-A','KRW-B']
        with self.assertRaises(ValueError):assess(r,s)
        r,s=self.ledger_fixture();s['checked_15m_windows']=1
        with self.assertRaises(ValueError):assess(r,s)
        r,s=self.ledger_fixture();r['verification_plan']['selected']=['KRW-B']
        with self.assertRaises(ValueError):assess(r,s)
    def test_reject_joint_count_mismatch(self):
        r,s=self.ledger_fixture();r['joint']['rows'][1]['status']='flow_not_confirmed'
        with self.assertRaises(ValueError):assess(r,s)
if __name__=='__main__':unittest.main()
