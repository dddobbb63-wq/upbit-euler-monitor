import unittest
from surge.orderbook_research import parse_book, depth_metrics, pair_metrics, Tracker

M='KRW-UP2'
def msg(ts=10000, ask_size=10):
    return {'type':'orderbook','code':M,'stream_type':'REALTIME','level':0,'timestamp':ts,
            'orderbook_units':[{'ask_price':101+i,'bid_price':100-i,
                              'ask_size':ask_size,'bid_size':20} for i in range(5)]}
def book(ts=10000, ask_size=10):
    return parse_book(msg(ts,ask_size),{M},ts+10)

class BookTests(unittest.TestCase):
    def test_imbalance_and_spread(self):
        r=depth_metrics(book())
        self.assertEqual(r['ask_depth_krw'],5150)
        self.assertEqual(r['bid_depth_krw'],9800)
        self.assertGreater(r['imbalance'],0)
        self.assertGreater(r['spread_bps'],0)
        self.assertGreater(r['microprice'],100.5)

    def test_invalid_book(self):
        for update in ({'level':100},{'stream_type':'SNAPSHOT'},{'timestamp':12000},
                       {'orderbook_units':[]},{'code':'KRW-X'}):
            with self.assertRaises(ValueError):
                parse_book(dict(msg(),**update),{M},10010)
        x=msg();x['orderbook_units'][0]['ask_price']=99
        with self.assertRaises(ValueError):
            parse_book(x,{M},10010)

    def test_pair_is_not_attribution(self):
        a=book();b=book(11000,5)
        t=(M,1,10500,10510,101,2,'BID')
        r=pair_metrics(a,b,[t,t])
        self.assertEqual(r['ask_net_reduction_krw'],2575)
        self.assertEqual(r['coincident_buy_upper_bound_krw'],202)
        self.assertEqual(r['status'],'observed_unreconciled')

    def test_late_trade_sell_or_other_market_excluded(self):
        a=book();b=book(11000,5)
        trades=[(M,1,10500,11011,101,2,'BID'),(M,2,10500,10510,101,2,'ASK'),
                ('KRW-X',3,10500,10510,101,2,'BID')]
        self.assertEqual(pair_metrics(a,b,trades)['coincident_buy_upper_bound_krw'],0)

    def test_depth_membership_not_depletion(self):
        a=book();b=book(11000)
        b['asks']=[(p+1,z) for p,z in b['asks']]
        r=pair_metrics(a,b,[])
        self.assertEqual(r['ask_levels_left_visible_depth'],1)
        self.assertEqual(r['ask_net_reduction_krw'],0)

    def test_gap_overflow_and_stale(self):
        self.assertEqual(pair_metrics(book(),book(16000),[])['status'],'unverified_pair')
        self.assertEqual(pair_metrics(book(),book(11000),[],True)['status'],'unverified_pair')
        b=book(11000);b['received']=18000
        self.assertEqual(pair_metrics(book(),b,[])['status'],'unverified_pair')

    def test_tracker_invalidates_and_staleness(self):
        t=Tracker({M});t.book(book())
        t.trade((M,1,10500,10510,101,2,'BID'))
        t.book(book(11000,5))
        self.assertEqual(t.report(11020)[0]['pair']['coincident_buy_upper_bound_krw'],202)
        self.assertEqual(t.report(17000)[0]['status'],'unknown_or_stale')
        self.assertEqual(t.book(book(11000))['status'],'nonmonotonic_book_reset')
        self.assertIsNone(t.report(11020)[0]['depth'])

    def test_increase(self):
        r=pair_metrics(book(),book(11000,20),[])
        self.assertEqual(r['ask_net_increase_krw'],5150)
        self.assertIsNone(r['coincident_buy_fraction'])

if __name__=='__main__':
    unittest.main()
