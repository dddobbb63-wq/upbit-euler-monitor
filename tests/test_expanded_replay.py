import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from surge.expanded_replay import select,digest,collect,EXCLUDED,COUNT,ExpandedClient,MAX_CALLS
from surge.market import Blocked,Store

class ExpandedTests(unittest.TestCase):
    def test_disjoint_deterministic(self):
        markets=['KRW-X'+str(i) for i in range(100)]+list(EXCLUDED)+['BTC-OTHER']
        pool,selected=select(markets)
        self.assertEqual(len(selected),COUNT)
        self.assertEqual((pool,selected),select(reversed(markets)))
        self.assertFalse(set(selected)&EXCLUDED)
        self.assertNotIn('BTC-OTHER',pool)
        self.assertEqual(len(set(selected)),COUNT)
        self.assertEqual(digest(selected),digest(select(markets)[1]))
    def test_insufficient_not_replaced(self):
        with self.assertRaises(ValueError):select(['KRW-X'])
    def test_budget_halts(self):
        c=ExpandedClient();c.calls=MAX_CALLS
        with self.assertRaises(Blocked):c.get('market/all')
    def test_partial_collection_retains_failed_market(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);s=Store(root/'history.sqlite3')
            try:
                with patch('surge.expanded_replay.fetch',return_value={'KRW-X:m5':'test'}),patch('surge.expanded_replay.verified',return_value=({},0,0)):
                    r=collect(ExpandedClient(),s,['KRW-X','KRW-Y'],0,3600,root)
                self.assertEqual(list(r),['KRW-X','KRW-Y'])
                self.assertEqual(r['KRW-X']['verified_m5_bars'],0)
                self.assertTrue(r['KRW-X']['errors'])
                self.assertTrue((root/'collection.json').exists())
            finally:s.close()
if __name__=='__main__':unittest.main()
