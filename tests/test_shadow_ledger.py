import unittest
from unittest.mock import patch
import subprocess
from surge.shadow_ledger import append,read,canonical,model_record

class LedgerTests(unittest.TestCase):
    @patch('surge.shadow_ledger.read')
    @patch('surge.shadow_ledger.subprocess.run')
    def test_check_only_and_create_only(self,run,read):
        read.return_value=None
        self.assertEqual(append('a/b','ledger/v1/x.json',b'abc'),'verified_not_written')
        run.assert_not_called()
        read.side_effect=[None,b'abc']
        self.assertEqual(append('a/b','ledger/v1/x.json',b'abc',True),'preserved')
        self.assertNotIn(b'"sha":',run.call_args.kwargs['input'])
    @patch('surge.shadow_ledger.read')
    @patch('surge.shadow_ledger.subprocess.run')
    def test_conflict_never_overwrite(self,run,read):
        read.return_value=b'old'
        with self.assertRaises(ValueError):append('a/b','x',b'new',True)
        self.assertEqual(append('a/b','x',b'old',True),'already_preserved')
        run.assert_not_called()
    @patch('surge.shadow_ledger.api')
    def test_only_404_is_missing(self,api):
        api.side_effect=subprocess.CalledProcessError(1,['gh'],stderr=b'gh: Not Found (HTTP 404)')
        self.assertIsNone(read('a/b','x'))
        api.side_effect=subprocess.CalledProcessError(1,['gh'],stderr=b'gh: Forbidden (HTTP 403)')
        with self.assertRaises(subprocess.CalledProcessError):read('a/b','x')
    def test_wrong_model_rejected(self):
        with self.assertRaises(ValueError):model_record(b'invalid')
        self.assertEqual(canonical({'b':2,'a':1}),b'{"a":1,"b":2}\n')
