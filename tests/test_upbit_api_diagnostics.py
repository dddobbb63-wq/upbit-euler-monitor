"""Regression tests for API error classification and bounded recovery."""
import io
import socket
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from surge.market import Upbit, Blocked, api_error_kind


class Response(io.StringIO):
    headers = {}


class ApiDiagnosticsTest(unittest.TestCase):
    def test_error_classification(self):
        self.assertEqual(api_error_kind(URLError(socket.gaierror(socket.EAI_AGAIN, 'temporary'))), 'dns_temporary')
        self.assertEqual(api_error_kind(URLError(socket.gaierror(socket.EAI_NONAME, 'unknown'))), 'dns_failure')
        self.assertEqual(api_error_kind(URLError(TimeoutError())), 'timeout')
        self.assertEqual(api_error_kind(ValueError()), 'invalid_payload')
        self.assertEqual(api_error_kind(HTTPError('', 503, '', None, None)), 'http_503')

    @patch('surge.market.urlopen')
    def test_permanent_dns_halts_without_retry(self, request):
        request.side_effect = URLError(socket.gaierror(socket.EAI_NONAME, 'unknown'))
        client = Upbit(spacing=0)
        with self.assertLogs('surge.market', level='WARNING') as logs:
            with self.assertRaisesRegex(Blocked, 'dns_failure'):
                client.markets()
        self.assertIn('endpoint=market/all kind=dns_failure', logs.output[0])
        with self.assertRaises(Blocked):
            client.tickers()
        self.assertEqual(request.call_count, 1)

    @patch('surge.market.time.sleep')
    @patch('surge.market.urlopen')
    def test_temporary_dns_recovers(self, request, sleep):
        request.side_effect = [URLError(socket.gaierror(socket.EAI_AGAIN, 'temporary')), Response('[]')]
        client = Upbit(spacing=0)
        self.assertEqual(client.get('market/all'), [])
        self.assertEqual(request.call_count, 2)
        self.assertFalse(client.halted)

    @patch('surge.market.time.sleep')
    @patch('surge.market.urlopen')
    def test_repeated_429_stops_all_new_calls(self, request, sleep):
        request.side_effect = HTTPError('', 429, 'limited', {'Retry-After': '2'}, None)
        client = Upbit(spacing=0)
        with patch.object(client, 'defer') as defer:
            with self.assertRaisesRegex(Blocked, '429 retry budget exhausted'):
                client.markets()
        self.assertEqual(defer.call_count, 4)
        with self.assertRaises(Blocked):
            client.tickers()
        self.assertEqual(request.call_count, 4)


if __name__ == '__main__':
    unittest.main()
