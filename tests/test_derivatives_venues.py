import unittest
from surge.derivatives_venues import bybit_oi,bybit_funding,okx_oi,okx_funding,bybit_contract,okx_contract,collect
from surge.futures import STEP
T=1800000000000//STEP*STEP
B='BTCUSDT'
O='BTC-USDT-SWAP'
class AlternativeDerivativesTests(unittest.TestCase):
    def test_bybit_oi(self):
        rows=[{'timestamp':str(T-i*STEP),'openInterest':str(120-i)} for i in (0,4,16,96)]
        f=bybit_oi({'symbol':B,'category':'linear','list':rows},B,T)
        self.assertAlmostEqual(f['oi_change_4h'],120/104-1)
        self.assertAlmostEqual(f['oi_change_24h'],4)
    def test_bybit_missing_and_future(self):
        data={'symbol':B,'category':'linear','list':[{'timestamp':str(T-2*STEP),'openInterest':'100'},{'timestamp':str(T+STEP),'openInterest':'900'}]}
        self.assertEqual(bybit_oi(data,B,T)['status'],'missing')
        with self.assertRaises(ValueError): bybit_oi(dict(data,symbol='ETHUSDT'),B,T)
    def test_bybit_funding(self):
        f=bybit_funding({'category':'linear','list':[{'symbol':B,'fundingRateTimestamp':str(T),'fundingRate':'-.001'}]},B,T)
        self.assertEqual(f['last_settled_rate'],-.001)
    def test_okx_oi_units(self):
        r={'instId':O,'instType':'SWAP','ts':str(T),'oi':'100','oiCcy':'10','oiUsd':'600000'}
        f=okx_oi([r],O,T)
        self.assertEqual(f['open_interest_contracts'],100)
        self.assertEqual(f['open_interest_base'],10)
        self.assertIsNone(f['oi_change_4h'])
        self.assertEqual(okx_oi([r],O,T+301000)['status'],'missing')
    def test_okx_realized_only(self):
        r={'instId':O,'instType':'SWAP','fundingTime':str(T),'fundingRate':'.002','realizedRate':'-.001'}
        self.assertEqual(okx_funding([r],O,T)['last_settled_rate'],-.001)
        self.assertEqual(okx_funding([dict(r,realizedRate='')],O,T)['status'],'missing')
    def test_identity(self):
        b={'symbol':B,'baseCoin':'BTC','quoteCoin':'USDT','settleCoin':'USDT','contractType':'LinearPerpetual','status':'Trading'}
        self.assertTrue(bybit_contract({'category':'linear','list':[b]},'BTC',B))
        self.assertFalse(bybit_contract({'category':'linear','list':[dict(b,baseCoin='ETH')]},'BTC',B))
        o={'instId':O,'instType':'SWAP','settleCcy':'USDT','ctType':'linear','state':'live','uly':'BTC-USDT'}
        self.assertTrue(okx_contract([o],'BTC',O))
        self.assertFalse(okx_contract([dict(o,ctType='inverse')],'BTC',O))
    def test_blocked(self):
        class Blocked:
            blocked=True
            def get(self,*args): raise AssertionError('must not call restricted venue')
        r=collect('bybit',Blocked(),T,assets=('BTC',))
        self.assertEqual(r['coverage']['oi'],0)
        self.assertEqual(r['records']['BTC']['reason'],'venue_restricted')
if __name__=='__main__': unittest.main()
