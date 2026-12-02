import unittest
from surge.market import Candle
from surge.dynamic_continuation import dynamic_pattern,STEP
from surge.dynamic_replay import suffix,signal_flags
from surge.continuation_research import candle_pattern

def make(start=0):
    # Six candles: 10-minute impulse, 10-minute pullback, 10-minute recovery.
    specs=[(100,104,99,104,4e6),(104,110,103,109,4e6),
           (109,109,107,107,1e6),(107,108,106,107,1e6),
           (107,109,106.5,108,2e6),(108,110,107,109,2e6)]
    return [Candle(start+i*STEP,o,h,l,c,q/o,q) for i,(o,h,l,c,q) in enumerate(specs)]

class DynamicTests(unittest.TestCase):
    def test_variable_duration(self):
        bars=make()
        r=dynamic_pattern(bars,6*STEP)
        self.assertEqual(r['status'],'second_leg_research_watch')
        self.assertEqual(r['peak_t'],STEP)
        self.assertEqual(r['trough_t'],3*STEP)
        self.assertEqual(candle_pattern(bars,6*STEP)['status'],'insufficient')
    def test_gap_and_future(self):
        bars=make()
        self.assertEqual(dynamic_pattern(bars[:-1],6*STEP)['status'],'insufficient')
        self.assertEqual(dynamic_pattern(bars[:2]+bars[3:],6*STEP)['status'],'insufficient')
        self.assertEqual(dynamic_pattern(bars,5*STEP)['status'],'insufficient')
        by={b.t:b for b in bars}
        del by[2*STEP]
        self.assertEqual([b.t for b in suffix(by,6*STEP)],[3*STEP,4*STEP,5*STEP])
    def test_volume_floor(self):
        bars=[Candle(b.t,b.open,b.high,b.low,b.close,b.volume,10) for b in make()]
        self.assertNotEqual(dynamic_pattern(bars,6*STEP)['status'],'second_leg_research_watch')
    def test_grids(self):
        f=d={'status':'second_leg_research_watch'}
        a=signal_flags(f,d,12,3600)
        self.assertTrue(all(a.values()))
        a=signal_flags({'status':'insufficient'},d,6,3900)
        self.assertEqual([k for k,v in a.items() if v],['dynamic_5m_suffix'])
        a=signal_flags(f,d,12,3900)
        self.assertFalse(a['fixed_hourly'])
        self.assertTrue(a['dynamic_5m_shared'])
if __name__=='__main__':unittest.main()
