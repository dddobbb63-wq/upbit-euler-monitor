import unittest
from surge.pressure_risk import assess, run, WINDOW
M='KRW-UP2'
END=100000

def fixture(buy=True,drop=False,fade=False,wide=False):
    books=[];trades=[]
    for i,t in enumerate(range(END-2*WINDOW,END,2000)):
        recent=t>=END-WINDOW
        bid_size=5 if recent and fade else 30
        ask=52 if wide and recent else 50.1
        books.append(dict(market=M,ts=t,received=t,asks=[(ask+j*.1,10) for j in range(5)],
                         bids=[(50-j*.1,bid_size) for j in range(5)]))
        p=50 if not recent or not drop else 50-(t-(END-WINDOW))/30000
        side='BID' if not recent or buy else 'ASK'
        trades.append((M,i,t,t,p,4000,side))
    return books,trades

class PressureTests(unittest.TestCase):
    def test_persistent_pressure(self):
        b,t=fixture()
        r=assess(M,b,t,END)
        self.assertEqual(r['status'],'consistent_observed_buy_pressure')
        self.assertEqual(r['current']['buy_share'],1)

    def test_disagreement_and_sell_pressure(self):
        b,t=fixture(buy=False,drop=True)
        r=assess(M,b,t,END)
        self.assertIn('book_trade_disagreement',r['flags'])
        self.assertEqual(r['status'],'pressure_risk_watch')

    def test_fading_depth_and_wide_spread(self):
        b,t=fixture(fade=True,wide=True)
        r=assess(M,b,t,END)
        self.assertIn('wide_spread',r['flags'])
        self.assertIn('positive_depth_not_persistent',r['flags'])

    def test_price_not_supported_by_buy_flow(self):
        b,t=fixture(drop=True)
        self.assertIn('buy_pressure_without_price_support',assess(M,b,t,END)['flags'])

    def test_no_future_or_duplicate_inflation(self):
        b,t=fixture()
        baseline=assess(M,b,t,END)
        t += [t[-1],(M,999,END-1,END+1,50,99999,'ASK')]
        self.assertEqual(assess(M,b,t,END),baseline)

    def test_missing_stale_and_conflicting(self):
        b,t=fixture()
        self.assertEqual(assess(M,b[:5],t,END)['status'],'insufficient')
        b,t=fixture();b[4]['ts']-=10000
        self.assertEqual(assess(M,b,t,END)['reason'],'stale_book')
        b,t=fixture();x=list(t[-1]);x[5]+=1;t.append(tuple(x))
        self.assertEqual(assess(M,b,t,END)['reason'],'conflicting_trade')

    def test_report_research_only(self):
        b,t=fixture()
        events=[{'type':'book','book':x} for x in b]+[{'type':'trade','trade':x} for x in t]
        r=run(events,END)
        self.assertEqual(r['mode'],'pressure_risk_research_only')
        self.assertEqual(r['counts'],{'consistent_observed_buy_pressure':1})

if __name__=='__main__':
    unittest.main()
