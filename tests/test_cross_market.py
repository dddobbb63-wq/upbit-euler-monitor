import unittest
from surge.cross_market import STEP, ASSETS, VENUES, normalize, features, compare, fetch, pair, scan

END=1800000000//STEP*STEP

def bars(mult=1, growth=1):
    return [[END-i*STEP,100+mult*(97-i),1,2 if i>4 else 2*growth] for i in range(97,0,-1)]

class CrossMarketTests(unittest.TestCase):
    def test_current_candle_excluded(self):
        data=[[END*1000,'1','1','1','1','1',(END+STEP)*1000-1,'1'],
              [(END-STEP)*1000,'1','1','1','2','3',END*1000-1,'6']]
        self.assertEqual(normalize('binance',data,END,'BTCUSDT'),[[END-STEP,2.,3.,6.]])
    def test_coinbase_no_quote_volume(self):
        self.assertEqual(normalize('coinbase',[[END-STEP,1,3,1,2,4]],END,'BTC-USD'),
                         [[END-STEP,2.,4.,None]])
    def test_pair_mismatch(self):
        with self.assertRaises(ValueError):
            normalize('upbit',[{'market':'KRW-ETH'}],END,'KRW-BTC')
    def test_gaps_not_filled(self):
        data=bars()
        self.assertEqual(features(data[:-3]+data[-2:],END)['status'],'missing')
        f=features(data[:20]+data[21:],END)
        self.assertEqual(f['status'],'ok')
        self.assertEqual(f['missing_24h_slots'],1)
        self.assertEqual(f['volume_baseline_hours'],22)
        self.assertEqual(f['volume_ratio_1h'],1)
    def test_insufficient_volume_baseline(self):
        f=features(bars()[-17:],END)
        self.assertEqual(f['status'],'ok')
        self.assertIsNone(f['volume_ratio_1h'])
        self.assertEqual(f['volume_baseline_hours'],3)
    def test_volume_ratio(self):
        f=features(bars(growth=5),END)
        self.assertEqual(f['status'],'ok')
        self.assertEqual(f['volume_ratio_1h'],5)
        self.assertEqual(f['volume_basis'],'native_quote')
        self.assertAlmostEqual(f['return_1h'],196/192-1)
    def test_base_volume(self):
        data=bars()
        for r in data: r[3]=None
        self.assertEqual(features(data,END)['volume_basis'],'base')
    def test_btc_adjustment_and_fx(self):
        l={'status':'ok','return_1h':.01,'last_close':100}
        f={'status':'ok','return_1h':.05,'last_close':110,'prior_1h_return':.02,'volume_ratio_1h':3}
        lb={'status':'ok','return_1h':.02}
        fb={'status':'ok','return_1h':.03}
        a=compare('binance',l,f,lb,fb)
        self.assertAlmostEqual(a['relative_return_gap_1h'],.03)
        self.assertIsNone(a['krw_price_gap'])
        self.assertAlmostEqual(compare('bithumb',l,f,lb,fb)['krw_price_gap'],.1)
        self.assertIsNone(compare('binance',l,f,lb,{'status':'missing'}))
    def test_mapping(self):
        self.assertEqual(pair('binance','BTC'),'BTCUSDT')
        with self.assertRaises(ValueError):
            pair('binance','UNKNOWN')
    def test_venue_failure_not_fabricated(self):
        class Offline:
            def get(self,*args): raise RuntimeError('unavailable')
        r=scan(Offline(),END)
        self.assertEqual(r['coverage'],dict.fromkeys(VENUES,0))
        self.assertEqual(r['rankings'],[])
        self.assertEqual(len(r['records']),len(ASSETS))
    def test_bithumb_to_uses_kst(self):
        class Capture:
            def get(self,venue,path,params):
                self.params=params
                return []
        c=Capture()
        fetch(c,'bithumb','BTC',END)
        from datetime import datetime,timezone,timedelta
        self.assertEqual(c.params['to'],datetime.fromtimestamp(END,timezone(timedelta(hours=9))).strftime('%Y-%m-%dT%H:%M:%S'))

if __name__=='__main__':
    unittest.main()
