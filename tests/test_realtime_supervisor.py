import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from surge.realtime_supervisor import run,MIN_FREE
from surge.realtime_chain_context import context
from surge.realtime_universe_intent import predict
from test_realtime_universe_intent import fixture

class SupervisorTests(unittest.TestCase):
    def test_disk_gate(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run(Path(d),1,90,runner=lambda *a,**k:self.fail(),free=lambda p:0),'disk_low')
    def test_retry_and_advance(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[];codes=iter([1,0])
            def runner(args,**kw):
                calls.append(args);return SimpleNamespace(returncode=next(codes))
            self.assertEqual(run(Path(d),2,90,runner=runner,sleep=lambda x:None,free=lambda p:MIN_FREE),'done')
            self.assertEqual(calls[0][calls[0].index('--slot')+1],'0')
            self.assertEqual(calls[1][calls[1].index('--slot')+1],'0')
            self.assertEqual(json.loads((Path(d)/'supervisor.json').read_text())['next_slot'],1)
    def test_failure_cap(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run(Path(d),5,90,runner=lambda *a,**k:SimpleNamespace(returncode=1),sleep=lambda x:None,free=lambda p:MIN_FREE),'failure_limit')
    def test_stale_generation(self):
        p=predict(fixture(),731)
        self.assertEqual(p['status'],'insufficient_or_stale')
    def test_chain_unknown(self):
        self.assertIsNone(context({'status':'unavailable'},'KRW-LINK',600,610)['direction'])
        self.assertEqual(context({'status':'received','source':{}},'KRW-LINK',600,610)['status'],'invalid_observation')
    def test_expanded_host_budget_is_explicit(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[]
            def runner(args,**kw):
                calls.append(args);return SimpleNamespace(returncode=0)
            self.assertEqual(run(Path(d),1,90,runner=runner,free=lambda p:MIN_FREE,limit=48),'done')
            self.assertEqual(calls[0][calls[0].index('--limit')+1],'48')
            self.assertEqual(json.loads((Path(d)/'supervisor.json').read_text())['verification_limit'],48)
            with self.assertRaises(ValueError):run(Path(d),1,90,runner=runner,limit=24)
if __name__=='__main__':unittest.main()
