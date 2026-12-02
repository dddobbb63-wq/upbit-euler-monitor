import unittest
from surge.cross_venue import normalize,features,fetch,Bar,STEP
from unittest.mock import patch

class VenueTests(unittest.TestCase):
    def test_normalization(self):
        r={'market':'KRW-BTC','candle_date_time_utc':'1970-01-01T00:00:00','opening_price':100,
           'high_price':102,'low_price':99,'trade_price':101,'candle_acc_trade_volume':3,'candle_acc_trade_price':301}
        for v in ('upbit','bithumb'):
            b=normalize(v,[r],0,STEP,'KRW-BTC')[0]
            self.assertEqual(b,Bar(0,100,102,99,101,3,301))
        b=normalize('binance',[[0,'100','102','99','101','3',299999,'301']],0,STEP,'BTCUSDT')[0]
        self.assertEqual(b,Bar(0,100,102,99,101,3,301))
        b=normalize('coinbase',[[0,99,102,100,101,3]],0,STEP,'BTC-USD')[0]
        self.assertIsNone(b.q)
    def test_missing_and_no_open_bar(self):
        data=[[0,99,102,100,101,3],[300,99,102,100,101,3]]
        self.assertEqual(list(normalize('coinbase',data,0,STEP,'BTC-USD')),[0])
        self.assertIsNone(features({},7200))
        with self.assertRaises(ValueError):normalize('coinbase',[data[0],data[0]],0,STEP,'BTC-USD')
    def test_relative_features(self):
        bars={i*STEP:Bar(i*STEP,100,102,99,101,3 if i<21 else 9,None) for i in range(24)}
        f=features(bars,24*STEP)
        self.assertEqual(f['relative_base_volume'],3)
        self.assertIsNone(f['relative_quote_turnover'])
        del bars[0]
        self.assertIsNone(features(bars,24*STEP))
    def test_unmapped_asset(self):
        with patch('surge.cross_venue.get') as g:
            with self.assertRaises(ValueError):fetch('upbit','FAKE',0,STEP)
            g.assert_not_called()

if __name__=='__main__':unittest.main()
