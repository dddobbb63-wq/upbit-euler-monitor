import io
import json
import unittest
from email.message import Message
from urllib.error import HTTPError, URLError
from research.api_access_probe import Probe, run, summarize, retry_delay

NOW=1796695000
MARKETS=[{"market":"KRW-BTC"},{"market":"KRW-ETH"},{"market":"BTC-ETH"}]
QUOTES=[{"market":m,"trade_price":100,"timestamp":NOW*1000,"trade_timestamp":(NOW-300)*1000}
        for m in ("KRW-BTC","KRW-ETH")]

class Response(io.BytesIO):
    status=200
    def __init__(self,rows):
        super().__init__(json.dumps(rows).encode())
        self.headers=Message()

def http(code, retry=None):
    headers=Message()
    if retry is not None: headers["Retry-After"]=retry
    return HTTPError("https://api.upbit.com/v1/test",code,"test",headers,io.BytesIO())

def probe(*results):
    iterator=iter(results)
    def opener(*args,**kwargs):
        result=next(iterator)
        if isinstance(result,Exception): raise result
        return Response(result)
    return Probe(opener=opener,sleep=lambda _:None,clock=lambda:NOW,monotonic=lambda:1)

class ApiAccessTests(unittest.TestCase):
    def test_full_inventory_and_sample(self):
        r=run(probe(MARKETS,MARKETS,QUOTES[:1],QUOTES,QUOTES))
        self.assertEqual(r["status"],"verified_endpoint_snapshot")
        self.assertEqual(r["fresh_ticker_rows"],2)
        self.assertEqual(r["calls"],5)
        self.assertFalse(r["promotion_allowed"])

    def test_http_418_halts_every_endpoint(self):
        r=run(probe(http(418)))
        self.assertEqual(r["calls"],1)
        self.assertTrue(r["halted"])
        self.assertEqual(r["events"][0]["http_status"],418)
        self.assertEqual(r["status"],"degraded")

    def test_429_retries_once_then_halts(self):
        r=run(probe(http(429,"2"),http(429,"2")))
        self.assertEqual(r["calls"],2)
        self.assertTrue(r["halted"])
        self.assertEqual(r["events"][0]["retry_after"],"2")

    def test_retry_after_exceeds_budget(self):
        r=run(probe(http(429,"60")))
        self.assertEqual(r["calls"],1)
        self.assertTrue(r["halted"])
        self.assertIsNone(retry_delay({"Retry-After":"NaN"},NOW))

    def test_timeout_retry(self):
        p=probe(URLError(TimeoutError()),MARKETS)
        self.assertEqual(p.request("test","market/all"),MARKETS)
        self.assertEqual([e["result"] for e in p.events],["timeout","ok"])

    def test_missing_duplicate_or_stale(self):
        self.assertIn("market_set_mismatch",summarize(MARKETS,QUOTES[:1],NOW)["quality_reasons"])
        self.assertEqual(summarize(MARKETS,QUOTES+QUOTES,NOW)["status"],"degraded")
        self.assertEqual(summarize(MARKETS,QUOTES,NOW+121)["status"],"degraded")

    def test_empty_and_invalid_response(self):
        p=probe([])
        self.assertIsNone(p.request("test","market/all"))
        self.assertEqual(p.events[0]["result"],"invalid_response")

if __name__=="__main__":
    unittest.main()
