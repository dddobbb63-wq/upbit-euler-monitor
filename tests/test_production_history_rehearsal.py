import unittest
from unittest.mock import Mock
from surge.production_history_rehearsal import eligible,inspect_backup
class ProductionHistoryTests(unittest.TestCase):
    def test_only_successful_default_branch_same_repo(self):
        run={"status":"completed","conclusion":"success","event":"schedule","head_branch":"main","path":".github/workflows/collect.yml","repository":{"id":1},"head_repository":{"id":1}}
        self.assertTrue(eligible(run,"main",1))
        for change in ({"event":"pull_request"},{"head_branch":"test"},{"conclusion":"failure"},{"head_repository":{"id":2}}):
            self.assertFalse(eligible({**run,**change},"main",1))
    def test_untrusted_run_never_downloaded(self):
        api=Mock(side_effect=[{"id":1,"default_branch":"main"},{"id":2,"event":"pull_request"}])
        with self.assertRaises(ValueError):
            inspect_backup("a/b",2,3,100,api)
        self.assertEqual(api.call_count,2)
