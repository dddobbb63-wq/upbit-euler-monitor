import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError,URLError
from surge.market import Upbit,Blocked,TransientFetch,Store,Candle,FRAMES,retryable_transport
from surge.ingest import collect_frames
T=1800000000//3600*3600

class RetryTests(unittest.TestCase):
    @patch('surge.market.time.sleep')
    @patch('surge.market.urlopen')
    def test_server_errors_classified(self,request,sleep):
        request.side_effect=HTTPError('',503,'Unavailable',{},None)
        with self.assertRaises(TransientFetch):Upbit(spacing=0).markets()
        self.assertEqual(request.call_count,4)
    @patch('surge.market.urlopen')
    def test_restrictions_stop_run(self,request):
        for code in (403,418,451):
            request.reset_mock()
            request.side_effect=HTTPError('',code,'Restricted',{},None)
            c=Upbit(spacing=0)
            with self.assertRaises(Blocked):c.markets()
            with self.assertRaises(Blocked):c.tickers()
            self.assertEqual(request.call_count,1)
    @patch('surge.market.urlopen')
    def test_long_retry_after_stops_run(self,request):
        request.side_effect=HTTPError('',429,'Limited',{'Retry-After':'120'},None)
        c=Upbit(spacing=0)
        with self.assertRaises(Blocked):c.markets()
        with self.assertRaises(Blocked):c.tickers()
        self.assertEqual(request.call_count,1)
    def test_only_temporary_errors(self):
        self.assertTrue(retryable_transport(URLError(TimeoutError())))
        for e in (ValueError('bad payload'),HTTPError('',429,'rate limit',{},None),HTTPError('',404,'missing',{},None),URLError('certificate invalid')):
            self.assertFalse(retryable_transport(e))

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'data.sqlite3')
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def test_partial_pages_preserved(self):
        calls=[]
        def fetch(client,m,f,end,start,cached):
            calls.append(cached)
            if not cached:
                yield [Candle(T-3600,100,101,99,100,1,100)],(T-3600,T)
                raise TransientFetch('temporary')
            self.assertEqual(cached,[(T-3600,T)])
            yield [Candle(T-7200,100,101,99,100,1,100)],(start,T-3600)
        with patch('surge.ingest.fetch_frame',side_effect=fetch):
            self.assertEqual(collect_frames(object(),self.store,T,[('KRW-BTC','h1')]),{})
        self.assertEqual(len(calls),2)
        self.assertEqual(len(self.store.bars('KRW-BTC','h1',T-7200,T)),2)
    def test_nontransient_not_retried(self):
        with patch('surge.ingest.fetch_frame',side_effect=ValueError('invalid payload')) as f:
            errors=collect_frames(object(),self.store,T,[('KRW-BTC','h1')])
        self.assertEqual(f.call_count,1);self.assertIn('h1',errors['KRW-BTC'])
    def test_budget_and_priority(self):
        calls=[]
        def fetch(client,m,f,*args):
            calls.append((m,f))
            raise TransientFetch('temporary')
        tasks=[('KRW-BTC','day'),('KRW-BTC','m15'),('KRW-BTC','h1')]
        with patch('surge.ingest.fetch_frame',side_effect=fetch):
            errors=collect_frames(object(),self.store,T,tasks,workers=1,recovery_budget=1)
        self.assertEqual(len(calls),4);self.assertEqual(calls[-1],('KRW-BTC','h1'))
        self.assertEqual(len(errors['KRW-BTC']),3)
    def test_blocked_never_retried(self):
        with patch('surge.ingest.fetch_frame',side_effect=Blocked('restricted')) as f:
            with self.assertRaises(Blocked):collect_frames(object(),self.store,T,[('KRW-BTC','h1')])
        self.assertEqual(f.call_count,1)
    def test_elapsed_budget(self):
        with patch('surge.ingest.fetch_frame',side_effect=TransientFetch('temporary')) as f:
            collect_frames(object(),self.store,T,[('KRW-BTC','h1')],recovery_seconds=0)
        self.assertEqual(f.call_count,1)
if __name__=='__main__':unittest.main()
