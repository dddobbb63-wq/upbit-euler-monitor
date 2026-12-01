import unittest
from surge.futures import STEP, contracts, oi_features, funding_features, premium_features, collect

END=1800000000000//STEP*STEP
S='BTCUSDT'
def oi(t,base,value): return {'symbol':S,'timestamp':t,'sumOpenInterest':str(base),'sumOpenInterestValue':str(value)}
def fund(t,rate): return {'symbol':S,'fundingTime':t,'fundingRate':str(rate)}

class FuturesTests(unittest.TestCase):
    def test_contract_identity(self):
        row={'baseAsset':'BTC','symbol':S,'quoteAsset':'USDT','contractType':'PERPETUAL','status':'TRADING'}
        self.assertEqual(contracts({'symbols':[row,dict(row,baseAsset='ETH'),dict(row,symbol='ETHUSDT')]}),{'BTC':S})
        self.assertEqual(contracts({'symbols':[dict(row,status='PENDING_TRADING')]}),{})
    def test_oi_quantity_not_notional(self):
        f=oi_features([oi(END-16*STEP,100,200),oi(END-4*STEP,110,220),oi(END,120,300)],S,END)
        self.assertAlmostEqual(f['oi_change_4h'],.2)
        self.assertAlmostEqual(f['notional_change_4h'],.5)
        self.assertAlmostEqual(f['oi_change_1h'],120/110-1)
        self.assertIsNone(f['oi_change_24h'])
    def test_future_oi_excluded(self):
        f=oi_features([oi(END,100,200),oi(END+STEP,999,999)],S,END)
        self.assertEqual(f['open_interest_base'],100)
    def test_stale_and_gap(self):
        self.assertEqual(oi_features([oi(END-2*STEP,100,200)],S,END)['status'],'missing')
        f=oi_features([oi(END-15*STEP,100,200),oi(END,120,300)],S,END)
        self.assertIsNone(f['oi_change_4h'])
    def test_wrong_symbol(self):
        with self.assertRaises(ValueError):
            oi_features([dict(oi(END,100,200),symbol='ETHUSDT')],S,END)
    def test_invalid_oi(self):
        with self.assertRaises(ValueError): oi_features([oi(END,float('nan'),1)],S,END)
        with self.assertRaises(ValueError): oi_features([oi(END,0,1)],S,END)
    def test_settled_funding_only(self):
        f=funding_features([fund(END-4*3600000,-.001),fund(END,.0001),fund(END+1,.1)],S,END)
        self.assertEqual(f['last_settled_rate'],.0001)
        self.assertEqual(f['last_interval_hours'],4)
        self.assertEqual(len(f['settled_history']),2)
    def test_premium(self):
        r={'symbol':S,'time':END,'markPrice':'101','indexPrice':'100','lastFundingRate':'-.0001','nextFundingTime':END+3600000}
        self.assertAlmostEqual(premium_features(r,S,END)['mark_index_premium'],.01)
        self.assertEqual(premium_features(r,S,END-1)['status'],'missing')
        self.assertEqual(premium_features(r,S,END+6*60000)['status'],'missing')
    def test_unavailable(self):
        class Offline:
            def get(self,*args): raise RuntimeError('restricted')
        r=collect(Offline(),END)
        self.assertEqual(r['status'],'unavailable')
        self.assertEqual(r['records'],{})
    def test_funding_stale(self):
        self.assertEqual(funding_features([fund(END-25*3600000,0)],S,END)['status'],'missing')

if __name__=='__main__': unittest.main()
