import unittest,tempfile
from pathlib import Path
from surge.oi_history import History,iso,HOUR
T=1800000000
def report(t,base=100,asset='BTC',lag=10):
    return {'venues':{'okx':{'venue':'okx','available_at_utc':iso(t+lag),'records':{
      asset:{'symbol':asset+'-USDT-SWAP','oi':{'status':'ok','timestamp_utc':iso(t),'open_interest_base':base}}}}}}
class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'oi.sqlite3'
        self.h=History(self.path)
    def tearDown(self):
        self.h.close();self.tmp.cleanup()
    def test_cold_start(self):
        r=self.h.process(report(T))
        self.assertEqual(r['history_rows'],1);self.assertEqual(r['coverage'],{'1':0,'4':0,'24':0})
    def test_intervals_and_reopen(self):
        for n in (24,4,1):
            self.h.process(report(T-n*HOUR,100))
        self.h.close();self.h=History(self.path)
        r=self.h.process(report(T,110))
        for c in r['records']['BTC']['changes'].values():
            self.assertAlmostEqual(c['change'],.1)
        self.assertEqual(r['coverage'],{'1':1,'4':1,'24':1})
    def test_tolerance(self):
        self.h.process(report(T-HOUR-301))
        self.assertIsNone(self.h.process(report(T))['records']['BTC']['changes']['1'])
        self.h.process(report(T-HOUR-300))
        c=self.h.process(report(T))['records']['BTC']['changes']['1']
        self.assertEqual(c['elapsed_seconds'],3900)
    def test_no_cross_asset_or_future_knowledge(self):
        self.h.process(report(T-HOUR,asset='ETH'))
        self.h.put('BTC-USDT-SWAP',T-HOUR,T+11,100)
        r=self.h.process(report(T,120))
        self.assertIsNone(r['records']['BTC']['changes']['1'])
    def test_duplicate_conflict(self):
        self.h.process(report(T))
        self.assertEqual(self.h.process(report(T))['history_rows'],1)
        with self.assertRaises(ValueError): self.h.process(report(T,200))
    def test_missing_and_stale(self):
        self.assertEqual(self.h.process(report(T,None))['history_rows'],0)
        self.assertEqual(self.h.process(report(T,lag=901))['history_rows'],0)
        self.assertEqual(self.h.process(report(T,lag=-1))['history_rows'],0)
    def test_no_notional_substitution(self):
        r=report(T,None)
        r['venues']['okx']['records']['BTC']['oi']['open_interest_notional_usd']=1000
        self.assertEqual(self.h.process(r)['history_rows'],0)
if __name__=='__main__': unittest.main()
