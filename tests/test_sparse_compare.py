import unittest
from surge.sparse_compare import compare

class CompareTests(unittest.TestCase):
    def test_immature_cohort_excluded(self):
        c={'available_at_utc':'2026-01-01T00:30:00+00:00','as_of_utc':'2026-01-01T00:00:00+00:00'}
        self.assertEqual(compare(None,[c],1767227400)['mature_cohorts'],0)
    def test_empty_is_not_success(self):
        self.assertEqual(compare(None,[],0)['models'],{})
