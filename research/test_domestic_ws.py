import unittest
from research.domestic_ws import State,subscription,atomic_json
from research.domestic_fast import inventory
from research.test_universe_discovery import T,domestic
from surge.cross_venue import iso,STEP
from tempfile import TemporaryDirectory
from pathlib import Path
import json

def event(t=T,ts=None,vol=10):
    return {"type":"candle.5m","code":"KRW-NEW","candle_date_time_utc":iso(t),
            "timestamp":ts if ts is not None else (t+10)*1000,"opening_price":100,
            "high_price":102,"low_price":99,"trade_price":101,
            "candle_acc_trade_volume":vol,"candle_acc_trade_price":vol*100}

def state(now=T):
    s=State(inventory([domestic("NEW","New Project"),domestic("OTHER","Other")]),now)
    s.begin(now);return s

class Stream(unittest.TestCase):
    def test_subscription_whole_universe(self):
        s=state();q=subscription(s.bars)
        self.assertEqual(q[1]["type"],"candle.5m")
        self.assertEqual(q[1]["codes"],["KRW-NEW","KRW-OTHER"])
    def test_replace_cumulative_not_sum(self):
        s=state()
        self.assertTrue(s.ingest(event(),T+20))
        self.assertTrue(s.ingest(event(),T+20))
        self.assertTrue(s.ingest(event(ts=(T+15)*1000,vol=20),T+20))
        self.assertEqual(s.bars["KRW-NEW"][T][1].v,20)
        self.assertEqual(s.duplicates,1)
    def test_out_of_order_cannot_overwrite(self):
        s=state();s.ingest(event(ts=(T+15)*1000,vol=20),T+20)
        self.assertFalse(s.ingest(event(),T+20))
        self.assertEqual(s.bars["KRW-NEW"][T][1].v,20)
    def test_invalid_revision_and_wrong_market(self):
        s=state();s.ingest(event(vol=20),T+20)
        self.assertFalse(s.ingest(event(ts=(T+15)*1000,vol=10),T+20))
        self.assertFalse(s.ingest(dict(event(),code="KRW-UNKNOWN"),T+20))
        self.assertEqual(s.invalid,2)
    def test_future_and_current_bars_excluded(self):
        s=state();self.assertFalse(s.ingest(event(T+STEP),T+20))
        s.ingest(event(),T+20)
        self.assertEqual(s.snapshot(T+20)["rows"]["NEW"]["observed_bars"],0)
        self.assertEqual(s.snapshot(T+STEP+20)["rows"]["NEW"]["observed_bars"],1)
    def test_disconnect_requires_new_warmup(self):
        s=state(T-25*STEP)
        self.assertTrue(s.snapshot(T+20)["warmed"])
        s.disconnect();self.assertFalse(s.snapshot(T+20)["warmed"])
        s.begin(T+20);self.assertFalse(s.snapshot(T+STEP+20)["warmed"])
        self.assertEqual(s.gaps,1)
    def test_no_fill_and_no_promotion(self):
        s=state(T-25*STEP);s.ingest(event(T-STEP),T+20)
        r=s.snapshot(T+20)
        self.assertEqual(r["rows"]["OTHER"]["observed_bars"],0)
        self.assertFalse(r["rows"]["NEW"]["research_flags"]["domestic"])
        self.assertFalse(r["promotion_allowed"])
    def test_atomic_write(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"summary.json";atomic_json(p,{"n":1});atomic_json(p,{"n":2})
            self.assertEqual(json.loads(p.read_text()),{"n":2})
            self.assertEqual(list(Path(d).iterdir()),[p])
if __name__=="__main__":unittest.main()
