import unittest
from surge.okx_liquidations import parse_message
T=1800000000000
def message(**changes):
    d={'ts':str(T),'sz':'3','bkPx':'100','side':'buy','posSide':'short'}
    d.update(changes)
    return {'arg':{'channel':'liquidation-orders'},'data':[{'instId':'BTC-USDT-SWAP','details':[d]}]}
class LiquidationTests(unittest.TestCase):
    def test_side_and_units(self):
        r=parse_message(message(),T+1)[0]
        self.assertEqual(r['order_side'],'buy');self.assertEqual(r['reported_position_side'],'short')
        self.assertEqual(r['contracts'],3);self.assertNotIn('usd_value',r)
    def test_future_and_invalid(self):
        for change in ({'ts':str(T+2)},{'sz':'nan'},{'bkPx':'0'},{'side':'unknown'}):
            self.assertEqual(parse_message(message(**change),T+1),[])
    def test_unreported_position(self):
        self.assertIsNone(parse_message(message(posSide='net'),T+1)[0]['reported_position_side'])
    def test_other_channel_and_instrument(self):
        m=message();m['arg']['channel']='trades'
        self.assertEqual(parse_message(m,T+1),[])
        m=message();m['data'][0]['instId']='BTC-USD-SWAP'
        self.assertEqual(parse_message(m,T+1),[])
if __name__=='__main__': unittest.main()
