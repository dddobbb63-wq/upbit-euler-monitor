import unittest

from surge.realtime_trades import Tape, parse_trade, metrics, report, subscription, MINUTE


def payload(**kwargs):
    data = dict(type='trade', code='KRW-UP2', stream_type='REALTIME',
                sequential_id=1, trade_timestamp=60000, trade_price=50,
                trade_volume=2, ask_bid='BID')
    data.update(kwargs)
    return data


class TapeTests(unittest.TestCase):
    def setUp(self):
        self.tape = Tape(':memory:')
        self.markets = {'KRW-UP2'}

    def tearDown(self):
        self.tape.close()

    def test_subscription(self):
        self.assertEqual(subscription(['KRW-BTC','KRW-UP2','KRW-BTC'])[1]['codes'],
                         ['KRW-BTC','KRW-UP2'])
        with self.assertRaises(ValueError):
            subscription(['USDT-BTC'])

    def test_invalid_trade(self):
        for patch in ({'trade_price':float('nan')},{'trade_volume':0},
                      {'stream_type':'SNAPSHOT'},{'ask_bid':'unknown'},
                      {'code':'KRW-X'},{'trade_timestamp':80000}):
            with self.assertRaises(ValueError):
                parse_trade(payload(**patch),self.markets,60001)

    def test_dedup_and_conflict(self):
        x = parse_trade(payload(),self.markets,60001)
        self.assertTrue(self.tape.add(x,'one'))
        self.assertFalse(self.tape.add(x,'two'))
        with self.assertRaises(ValueError):
            self.tape.add(parse_trade(payload(trade_price=51),self.markets,60001),'one')

    def test_no_future_and_session_isolation(self):
        for sid, ts, rec, session in [(1,60000,60001,'one'),
                (2,60001,65001,'one'),(3,60002,60003,'two')]:
            x = parse_trade(payload(sequential_id=sid,trade_timestamp=ts),self.markets,rec)
            self.tape.add(x,session)
        rows = self.tape.minute_rows('one',60000,120000,64000)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][2],100)
        self.assertEqual(rows[0][4],1)

    def test_growth_and_buy_share(self):
        rows={0:(100,50,1,1,1),60000:(200,100,2,1,1),
              120000:(600,450,4,3,1)}
        out=metrics(rows,180000,1)
        self.assertEqual(out['value_growth'],2)
        self.assertEqual(out['growth_acceleration'],1)
        self.assertEqual(out['buy_value_share'],.75)
        self.assertEqual(out['cvd_krw'],300)
        self.assertIsNone(out['rvol20'])
        self.assertFalse(out['meets_research_value_floor'])

    def test_missing_or_delayed_is_unknown(self):
        rows={0:(100,50,1,1,1),120000:(600,450,4,3,1)}
        self.assertEqual(metrics(rows,180000,1)['status'],'insufficient_observed_windows')
        rows[60000]=(200,100,2,1,5001)
        self.assertEqual(metrics(rows,180000,1)['status'],'insufficient_observed_windows')

    def test_no_partial_minute(self):
        for i in range(1,6):
            ts=i*MINUTE+1
            x=parse_trade(payload(sequential_id=i,trade_timestamp=ts),self.markets,ts+1)
            self.tape.add(x,'one')
        r=report(self.tape,self.markets,'one',60001,300002,310000)
        self.assertEqual(r['closed_end_ms'],300000)
        self.assertEqual(r['rows'][0]['windows']['1']['status'],'observed_unreconciled')
        self.assertEqual(r['rows'][0]['windows']['3']['status'],'insufficient_observed_windows')

    def test_baseline_uses_only_prior_windows(self):
        rows={i*MINUTE:(100,50,1,1,1) for i in range(20)}
        rows[20*MINUTE]=(500,400,1,1,1)
        self.assertEqual(metrics(rows,21*MINUTE,1)['rvol20'],5)


if __name__ == '__main__':
    unittest.main()
