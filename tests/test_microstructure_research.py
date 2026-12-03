import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from surge.microstructure_research import normalize_ticks,reconcile,trade_metrics,book,book_change,Client
from surge.cross_venue import Bar

def tick(seq,t,p,v,side='BID'):
    return {'market':'KRW-X','sequential_id':seq,'timestamp':t*1000,'trade_price':p,'trade_volume':v,'ask_bid':side}

def rawbook(t,scale=1):
    return [{'market':'KRW-X','timestamp':t*1000,'orderbook_units':[
        {'ask_price':101+i,'ask_size':scale,'bid_price':100-i,'bid_size':2} for i in range(5)]}]

class MicroTests(unittest.TestCase):
    def test_ticks_reconcile_and_signed_metrics(self):
        pages=[[tick(4,590,103,2),tick(3,310,102,1,'ASK'),
                tick(2,290,101,1),tick(1,10,100,1,'ASK')]]
        rows,covered=normalize_ticks(pages,'KRW-X',0,600,605)
        self.assertTrue(covered)
        bars={0:Bar(0,100,101,100,101,2,201),300:Bar(300,102,103,102,103,3,308)}
        self.assertTrue(reconcile(rows,bars,0,600))
        m=trade_metrics(rows,600)
        self.assertAlmostEqual(m['5']['buy_acceleration'],206/101)
        self.assertEqual(m['5']['recent']['cvd_krw'],104)
        self.assertIsNone(m['1']['buy_acceleration'])
        self.assertFalse(reconcile(rows[:-1],bars,0,600))
    def test_duplicate_wrong_market_future_and_order(self):
        a=tick(1,100,100,1);b=tick(2,101,100,1)
        for pages in ([[a,a]],[[a,b]],[[dict(a,market='KRW-Y')]],[[tick(1,700,100,1)]]):
            with self.assertRaises(ValueError):normalize_ticks(pages,'KRW-X',0,600,605)
    def test_page_limit_is_not_complete(self):
        rows=[tick(i,500-i//2,100,1) for i in range(500)]
        _,covered=normalize_ticks([rows],'KRW-X',0,600,605)
        self.assertFalse(covered)
    def test_book_changes(self):
        samples=[book(rawbook(t,scale),'KRW-X',t+.1) for t,scale in ((100,2),(102,1.5),(105,1))]
        self.assertAlmostEqual(book_change(samples)['top5_ask_change'],-.5)
        self.assertIsNone(book_change([samples[0]]*3))
        with self.assertRaises(ValueError):book(rawbook(100),'KRW-X',111)
        with self.assertRaises(ValueError):book(rawbook(100),'KRW-X',99)
    def test_restricted_global_halt(self):
        calls=[]
        def fetch(*a,**k):
            calls.append(a)
            raise HTTPError('https://example.com',429,'limit',{},None)
        client=Client(fetch)
        with patch('surge.microstructure_research.time.sleep'):
            with self.assertRaises(HTTPError):client.get('/orderbook',markets='KRW-X')
            with self.assertRaises(OSError):client.get('/orderbook',markets='KRW-Y')
        self.assertEqual((client.calls,client.halted,len(calls)),(1,429,1))
if __name__=='__main__':unittest.main()
