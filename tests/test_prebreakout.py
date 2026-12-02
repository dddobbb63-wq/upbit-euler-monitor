import unittest
from surge.market import Candle
from surge.prebreakout import features,flags,STEP

def make():
    base=[Candle(i*STEP,100,100.5,99.5,100,10000,1e6) for i in range(21)]
    for i in range(3):
        o=100+i*.3;c=o+.3
        base.append(Candle((21+i)*STEP,o,c+.05,o-.05,c,30000,3e6))
    return base

class PrebreakoutTests(unittest.TestCase):
    def test_compression_acceleration(self):
        seq=make()
        f=features(seq,24*STEP)
        self.assertTrue(all(flags(f).values()))
        self.assertEqual(f['relative_turnover'],3)
    def test_future_or_gap(self):
        seq=make()
        self.assertIsNone(features(seq,23*STEP))
        self.assertIsNone(features(seq[:-1],24*STEP))
        self.assertFalse(any(flags(None).values()))
    def test_no_chasing(self):
        seq=make()
        seq[-1]=Candle(23*STEP,100.6,109,100.5,108,30000,3e6)
        self.assertFalse(any(flags(features(seq,24*STEP)).values()))
    def test_no_tiny_turnover(self):
        seq=[Candle(b.t,b.open,b.high,b.low,b.close,b.volume,b.value/100) for b in make()]
        self.assertFalse(any(flags(features(seq,24*STEP)).values()))
if __name__=='__main__':unittest.main()
