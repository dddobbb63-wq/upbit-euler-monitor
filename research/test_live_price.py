import unittest
from urllib.error import HTTPError
from research import live_price as p

NOW = 1800000000
def tick(m="KRW-MPLX", price=57.5, when=NOW-1):
    return {"market": m, "trade_price": price, "trade_timestamp": when*1000}

def run(get, markets=None):
    return p.collect(markets, get=get, clock=lambda: NOW, sleep=lambda _: None)

class LivePriceTest(unittest.TestCase):
    def test_all_markets(self):
        def get(path, **kwargs):
            if path == "/market/all":
                return [{"market":"KRW-MPLX"},{"market":"KRW-BTC"},{"market":"BTC-ETH"}]
            return [tick(m) for m in kwargs["markets"].split(",")]
        s = run(get)
        self.assertEqual((s["status"],s["market_count"],s["fresh_count"]),("ready",2,2))
        self.assertEqual(p.quote(s,"KRW-MPLX",NOW)["current_price"],57.5)
        self.assertIsNone(s["production_signal"])
    def test_stale_at_read(self):
        s = run(lambda *a,**k:[tick()],["KRW-MPLX"])
        q = p.quote(s,"KRW-MPLX",NOW+91)
        self.assertEqual(q["status"],"stale")
        self.assertIsNone(q["current_price"])
        self.assertEqual(q["last_observed_price"],57.5)
    def test_old_trade_even_with_fresh_receipt(self):
        s = run(lambda path,**k:[tick(when=NOW-121)] if path=="/ticker" else [],["KRW-MPLX"])
        self.assertEqual(s["status"],"hold")
        self.assertIsNone(p.quote(s,"KRW-MPLX",NOW)["current_price"])
    def test_fallback_same_market(self):
        def get(path, **k):
            if path=="/ticker": return []
            return [{"market":"KRW-MPLX","trade_price":58,"timestamp":(NOW-1)*1000}]
        s = run(get,["KRW-MPLX"])
        self.assertEqual(p.quote(s,"KRW-MPLX",NOW)["source"],"upbit_trades")
    def test_restriction_no_fallback(self):
        calls=[]
        def get(path,**k):
            calls.append(path)
            raise HTTPError("https://api.upbit.com",429,"limited",{},None)
        s=run(get,["KRW-MPLX"])
        self.assertEqual(calls,["/ticker"])
        self.assertEqual(s["halted"],429)
        self.assertEqual(s["status"],"hold")
    def test_wrong_or_duplicate_market(self):
        for bad in ([tick("KRW-BTC")],[tick(),tick()]):
            s=run(lambda path,**k:bad if path=="/ticker" else [],["KRW-MPLX"])
            self.assertEqual(s["status"],"hold")
    def test_bad_price_future(self):
        for bad in (tick(price=float("nan")),tick(price=True),tick(when=NOW+1)):
            s=run(lambda path,**k:[bad] if path=="/ticker" else [],["KRW-MPLX"])
            self.assertEqual(s["status"],"hold")
    def test_partial_coverage(self):
        s=run(lambda path,**k:[{"market":"KRW-MPLX"},{"market":"KRW-BTC"}] if path=="/market/all" else [tick()])
        self.assertEqual(s["status"],"partial")
        self.assertEqual(s["missing_markets"],["KRW-BTC"])
    def test_missing_inventory(self):
        s=run(lambda *a,**k:[])
        self.assertEqual(s["status"],"hold")
        self.assertIsNone(s["market_count"])
    def test_moves_use_observed_intervals(self):
        def snapshot(t,price):
            return p.collect(["KRW-MPLX"],get=lambda *a,**k:[tick(price=price,when=t-1)],clock=lambda:t,sleep=lambda _:None)
        a,b,c=snapshot(NOW-300,50),snapshot(NOW-60,55),snapshot(NOW,60)
        res=p.movements(c,[a,b],NOW)
        self.assertAlmostEqual(res["60"]["rows"][0]["return"],60/55-1)
        self.assertAlmostEqual(res["300"]["rows"][0]["return"],.2)
        self.assertEqual(p.movements(c,[],NOW)["60"]["status"],"insufficient_history")
    def test_stale_snapshot_not_ranked(self):
        a=run(lambda *a,**k:[tick()],["KRW-MPLX"])
        self.assertEqual(p.movements(a,[],NOW+100)["60"]["rows"],[])
    def test_missing_market_not_zero(self):
        s=run(lambda *a,**k:[tick()],["KRW-MPLX"])
        self.assertIsNone(p.quote(s,"KRW-BTC",NOW)["current_price"])
    def test_stale_and_missing_separate(self):
        s = run(lambda path,**k:[{"market":"KRW-MPLX"},{"market":"KRW-BTC"}] if path=="/market/all" else [tick(when=NOW-121)])
        self.assertEqual(s["observed_count"],1)
        self.assertEqual(s["stale_markets"],["KRW-MPLX"])
        self.assertEqual(s["missing_markets"],["KRW-BTC"])
    def test_partial_restriction_blocks_price(self):
        markets=["KRW-A%03d"%i for i in range(81)]
        def get(path,**k):
            group=k["markets"].split(",")
            if len(group)==1: raise HTTPError("https://api.upbit.com",429,"limited",{},None)
            return [tick(m) for m in group]
        s=run(get,markets)
        self.assertEqual(s["halted"],429)
        self.assertIsNone(p.quote(s,markets[0],NOW)["current_price"])
    def test_future_snapshot_rejected(self):
        s=run(lambda *a,**k:[tick()],["KRW-MPLX"])
        s["captured_at"]=NOW+1
        self.assertIsNone(p.quote(s,"KRW-MPLX",NOW)["current_price"])
    def test_row_after_capture_rejected(self):
        s=run(lambda *a,**k:[tick()],["KRW-MPLX"])
        s["captured_at"]=NOW-1
        self.assertIsNone(p.quote(s,"KRW-MPLX",NOW)["current_price"])
    def test_large_inventory_rejected(self):
        s=run(lambda *a,**k:[{"market":"KRW-X%04d"%i} for i in range(p.MAX_MARKETS+1)])
        self.assertEqual(s["status"],"hold")
        self.assertEqual(s["calls"],1)
    def test_atomic_write_preserves_old_on_invalid(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"latest.json"
            p.write(path,{"price":57})
            with self.assertRaises(ValueError):p.write(path,{"price":float("nan")})
            self.assertEqual(path.read_text(),'{"price":57}')
            self.assertEqual(list(Path(d).iterdir()),[path])
    def test_complete_universe_with_stale_trades_is_transport_success(self):
        s=run(lambda path,**k:[{"market":"KRW-MPLX"},{"market":"KRW-BTC"}] if path=="/market/all" else [tick(),tick("KRW-BTC",when=NOW-121)])
        self.assertEqual(s["coverage_status"],"complete")
        self.assertEqual(s["status"],"partial")
        self.assertEqual(p.capture_exit_code(s),0)
        self.assertIsNone(p.quote(s,"KRW-BTC",NOW)["current_price"])
    def test_incomplete_capture_fails(self):
        s=run(lambda path,**k:[{"market":"KRW-MPLX"},{"market":"KRW-BTC"}] if path=="/market/all" else [tick()])
        self.assertEqual(s["coverage_status"],"incomplete")
        self.assertEqual(p.capture_exit_code(s),2)
    def test_no_fresh_trade_fails(self):
        s=run(lambda path,**k:[{"market":"KRW-MPLX"}] if path=="/market/all" else [tick(when=NOW-121)])
        self.assertEqual(s["coverage_status"],"complete")
        self.assertEqual(p.capture_exit_code(s),2)
    def test_selected_stale_fails(self):
        s=run(lambda path,**k:[tick(when=NOW-121)] if path=="/ticker" else [],["KRW-MPLX"])
        self.assertEqual(p.capture_exit_code(s),2)
if __name__=="__main__":
    unittest.main()
