import unittest
from surge.market import Candle, Frame
from surge.sparse_research import sparse_window

class SparseTests(unittest.TestCase):
    def setUp(self):
        self.frame = Frame('candles/minutes/15', 5, 900)
        self.bars = [Candle(t, 10, 10, 10, 10, 2, 20) for t in (0, 2700, 3600)]
    def test_verified_gaps(self):
        w = sparse_window(self.frame, 4500, self.bars, [(0,4500)])
        self.assertEqual(len(w.bars), 5)
        self.assertEqual(w.quality['observed'], 3)
        self.assertEqual(w.quality['synthetic_intervals'], 2)
        self.assertEqual(sum(b.volume for b in w.bars), 6)
    def test_unknown_gap(self):
        w = sparse_window(self.frame, 4500, self.bars, [(0,900),(2700,4500)])
        self.assertEqual(len(w.bars), 2)
    def test_suspect_gap(self):
        w = sparse_window(self.frame, 4500, self.bars, [(0,4500)], [1800])
        self.assertEqual(len(w.bars), 2)
    def test_no_future_anchor(self):
        w = sparse_window(self.frame, 4500, self.bars[1:], [(0,4500)])
        self.assertEqual(len(w.bars), 2)
    def test_future_excluded(self):
        w = sparse_window(self.frame, 4500, self.bars+[Candle(4500,99,99,99,99,1,99)], [(0,5400)])
        self.assertEqual(w.bars[-1].close, 10)

    def test_zero_volume_indicators(self):
        from surge.indicators import indicators
        bars = [Candle(i*900,10,10,10,10,0,0) for i in range(60)]
        result = indicators(bars)
        for key in ('cmf','vwap20','obv_trend20','rvol20'):
            self.assertIsNone(result[key])
        self.assertFalse(result['wyckoff']['absorption'])

    def test_research_features(self):
        from surge.sparse_research import research_features
        result = research_features(self.frame,4500,self.bars,[(0,4500)])
        self.assertEqual(result['quality']['normalized_contiguous'],5)
        self.assertEqual(result['features']['close'],10)

    def test_reversal_independent_of_production_gate(self):
        from surge.sparse_research import reversal_priority
        features = {'week':{'rsi':26},'day':{'rvol20':2.7,'bb_prior_width_percentile':.075,
                    'macd_hist':.07,'wyckoff':{'spring_reclaim':True}},
                    'h1':{'rvol20':1},'m15':{'rvol20':1}}
        self.assertGreater(reversal_priority(features,{})['score'],60)
        self.assertIsNone(reversal_priority(features,{'h1':{'api_error':'timeout'}}))
        features['h1']['rvol20']=None
        self.assertIsNone(reversal_priority(features,{}))

    def test_trade_unknown_gap_rejected(self):
        from surge.sparse_research import research_trade_flow
        w = sparse_window(self.frame,3600,self.bars,[(0,900),(2700,3600)])
        result = research_trade_flow(None,'KRW-X',3600,w)
        self.assertEqual(result['reason'],'closed_m15_candles_missing')
