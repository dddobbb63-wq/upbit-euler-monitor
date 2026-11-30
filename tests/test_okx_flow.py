import unittest
from surge.okx_flow import reconcile,MINUTE,collect_one
S='BTC-USDT-SWAP';START=1800000000000;END=START+MINUTE
def trade(i,side,size,ts=START):
    return {'instId':S,'tradeId':str(i),'side':side,'sz':str(size),'ts':str(ts),'px':'100'}
def candle(size,confirm='1'):
    return [str(START),'100','100','100','100',str(size),'1','100',confirm]
class OKXFlowTests(unittest.TestCase):
    def test_verified_cvd(self):
        r=reconcile([trade(1,'buy',7),trade(2,'sell',3)],[candle(10)],S,START,END)
        self.assertEqual(r['status'],'verified');self.assertEqual(r['cvd_contracts'],4)
        self.assertAlmostEqual(r['buy_contract_share'],.7)
    def test_incomplete(self):
        r=reconcile([trade(1,'buy',7)],[candle(10)],S,START,END)
        self.assertIsNone(r['cvd_contracts']);self.assertEqual(r['reason'],'trade_volume_not_reconciled')
    def test_duplicates_and_boundaries(self):
        t=trade(1,'buy',7)
        r=reconcile([t,t,trade(2,'sell',3),trade(3,'sell',100,END)],[candle(10)],S,START,END)
        self.assertEqual(r['trade_count'],2)
        with self.assertRaises(ValueError):
            reconcile([t,trade(1,'sell',7)],[candle(10)],S,START,END)
    def test_unconfirmed(self):
        self.assertEqual(reconcile([trade(1,'buy',7)],[candle(7,'0')],S,START,END)['status'],'missing')
    def test_wrong_symbol(self):
        with self.assertRaises(ValueError):
            reconcile([dict(trade(1,'buy',7),instId='ETH-USDT-SWAP')],[candle(7)],S,START,END)
    def test_zero_volume(self):
        self.assertIsNone(reconcile([],[candle(0)],S,START,END)['cvd_contracts'])
    def test_paginated_exact(self):
        class Fake:
            def get(self,path,params):
                if path.endswith('instruments'):
                    return [{'instId':S,'instType':'SWAP','settleCcy':'USDT','ctType':'linear','state':'live','uly':'BTC-USDT'}]
                if path.endswith('candles'):return [candle(10)]
                if 'after' not in params:return [trade(2,'sell',3,START+1000)]
                return [trade(1,'buy',7)]
        r=collect_one(Fake(),'BTC',START,END)
        self.assertEqual(r['status'],'verified');self.assertEqual(r['pages'],2)
if __name__=='__main__': unittest.main()
