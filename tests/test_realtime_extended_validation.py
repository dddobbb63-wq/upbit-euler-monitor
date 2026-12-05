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
    def test_long_acceptance_requires_actual_15m(self):
        r={'mode':'whole_universe_joint_research_v1','status':'diagnostic',
           'trade':{'closed_end_ms':3000000,'first_received_ms':60000,'rows':[{'market':'KRW-A'}]},
           'book':{'termination':'duration_limit'},'checked':{'rows':[{'status':'checked','accumulation_research':{}}]},
           'joint':{'rows':[{'market':'KRW-A'}],'counts':{'flow_unknown':1}},
           'coverage':{'rows':{'KRW-A':{}},'states':{'book_only':1}}}
        self.assertFalse(assess(r,{'market_count':1})['passed'])
        r['checked']['rows'][0]['accumulation_research']['15']={'status':'aggregate_checked_research'}
        self.assertTrue(assess(r,{'market_count':1})['passed'])
        r['trade']['closed_end_ms']=600000
        self.assertFalse(assess(r,{'market_count':1})['passed'])
if __name__=='__main__':unittest.main()
