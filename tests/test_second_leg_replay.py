import tempfile
import unittest
from pathlib import Path

from surge.market import Candle,Store
from surge.second_leg_replay import cohort,verified,label,stats,evaluate,HOUR,HORIZON,STEP
from surge.continuation_research import candle_pattern

M='KRW-TST'

def candle(t,p=100,high=101,low=99,close=100,value=2000000):
    return Candle(t,p,high,low,close,value/p,value)


class ReplayTests(unittest.TestCase):
    def test_fixed_universe_separate_cases(self):
        ms=['KRW-'+str(i) for i in range(20)]+['KRW-BTC','KRW-UP2','KRW-POD','KRW-USDT']
        a=cohort(ms)
        self.assertEqual(a,cohort(reversed(ms)))
        self.assertEqual(len(a['hash_sample']),8)
        self.assertEqual(a['known_cases'],['KRW-POD','KRW-UP2'])
        self.assertNotIn('KRW-USDT',a['hash_sample'])
        self.assertFalse(set(a['hash_sample'])&set(a['known_cases']))

    def test_verified_parent_and_gap(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(Path(d)/'history.sqlite3')
            try:
                kids=[candle(t) for t in range(0,HOUR,STEP)]
                s.save_page(M,'m5',kids,(0,HOUR))
                self.assertEqual(verified(s,M,0,HOUR)[1],0)
                p=Candle(0,100,101,99,100,sum(b.volume for b in kids),sum(b.value for b in kids))
                s.save_page(M,'h1',[p],(0,HOUR))
                b,good,bad=verified(s,M,0,HOUR)
                self.assertEqual((len(b),good,bad),(12,1,0))
                s.save_page(M,'h1',[Candle(0,100,101,99,100,p.volume+10,p.value)],(0,HOUR))
                self.assertEqual(verified(s,M,0,HOUR)[2],1)
                self.assertFalse(verified(s,M,0,HOUR)[0])
            finally:s.close()

    def test_label_strictly_after_decision_and_full_path(self):
        decision=HOUR+STEP
        entry=decision+STEP
        b={t:candle(t) for t in range(entry,decision+HORIZON,STEP)}
        b[decision]=candle(decision,100,120)
        self.assertFalse(label(b,decision)['positive'])
        b[entry]=candle(entry,100,106)
        self.assertTrue(label(b,decision)['positive'])
        self.assertLess(label(b,decision)['net_return'],.05)
        self.assertAlmostEqual(label(b,decision)['adverse_excursion'],-.01)
        del b[entry+STEP]
        self.assertIsNone(label(b,decision))

    def test_unknown_bounds(self):
        r=stats([None,{'positive':True,'net_return':.04,'adverse_excursion':-.01}])
        self.assertEqual(r['event_rate_bounds'],[.5,1])
        self.assertEqual(r['label_coverage'],.5)
        self.assertIsNone(stats([None])['known_event_rate'])

    def test_empty_pattern_and_split_no_fake_negatives(self):
        self.assertEqual(candle_pattern(None,HOUR)['status'],'insufficient')
        with tempfile.TemporaryDirectory() as d:
            s=Store(Path(d)/'history.sqlite3')
            try:
                r=evaluate(s,[M],0,90*86400)
                for part in r['splits'].values():
                    self.assertGreater(part['pattern_counts']['insufficient'],0)
                    self.assertEqual(part['comparison']['all_first_leg']['opportunities'],0)
                    self.assertIsNone(part['comparison']['second_leg_watch']['known_event_rate'])
            finally:s.close()

if __name__=='__main__':unittest.main()
