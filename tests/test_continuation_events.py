import unittest
from random import Random
from surge.market import Candle
from surge.dynamic_continuation import dynamic_pattern
from dynamic_reference import reference_pattern
from surge.continuation_events import event_grid,summarize_events
from surge.second_leg_replay import STEP,HORIZON,DELAY

def bar(t,p=100,h=101,l=99,c=100):
    return Candle(t,p,h,l,c,100,1e7)

class EventTests(unittest.TestCase):
    def test_random_exact_reference_parity(self):
        rnd=Random(472)
        for _ in range(400):
            seq=[];price=100
            for i in range(rnd.randint(3,24)):
                close=price*(1+rnd.uniform(-.06,.06))
                seq.append(Candle(i*STEP,price,max(price,close)*1.003,
                                  min(price,close)*.997,close,100,rnd.uniform(1e5,1e7)))
                price=close
            end=len(seq)*STEP
            self.assertEqual(dynamic_pattern(seq,end),reference_pattern(seq,end))
    def test_invalid_reference_parity(self):
        for seq,end in (([],300),([bar(0),bar(600)],900),([bar(0)],100)):
            self.assertEqual(dynamic_pattern(seq,end),reference_pattern(seq,end))
    def test_overlap_and_lead(self):
        decisions=[0,STEP,2*STEP]
        bars={t:bar(t) for t in range(STEP, HORIZON+4*STEP,STEP)}
        bars[6*STEP]=bar(6*STEP,h=106)
        r=event_grid(bars,decisions,{'all':[0,STEP],'none':[]})
        self.assertEqual(r['known_events'],1)
        self.assertEqual(r['positive_windows'],3)
        self.assertEqual(r['strategies']['all']['duplicate_positive_signals'],1)
        self.assertEqual(r['strategies']['all']['early_captured_events'],1)
        self.assertEqual(r['strategies']['all']['lead_seconds'],[5*STEP])
        out=summarize_events([r],('all','none'))
        self.assertEqual(out['strategies']['all']['event_recall'],1)
        self.assertEqual(out['strategies']['none']['event_recall'],0)
    def test_unknown_no_fake_negative(self):
        r=event_grid({},[0],{'a':[0]})
        self.assertEqual(r['unknown_grid'],1)
        self.assertEqual(r['strategies']['a']['unknown_selected'],1)
        self.assertIsNone(summarize_events([r],('a',))['strategies']['a']['event_recall'])

if __name__=='__main__':unittest.main()
