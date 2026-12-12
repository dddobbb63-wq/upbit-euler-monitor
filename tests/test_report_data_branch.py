import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from surge.report_publish import git, REPORTS
from surge.report_data_branch import DATA_BRANCH, inventory, verify_seed, publish_candidate

class ReportDataBranchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.remote = self.root / "remote.git"
        self.local = self.root / "local"
        git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        git(self.root, "clone", str(self.remote), str(self.local))
        git(self.local, "config", "user.name", "Test")
        git(self.local, "config", "user.email", "test@example.invalid")
        for paths in REPORTS.values():
            for path in paths:
                f = self.local / path
                f.parent.mkdir(exist_ok=True, parents=True)
                f.write_text("old")
        (self.local / "code.py").write_text("source")
        git(self.local, "add", ".")
        git(self.local, "commit", "-m", "source")
        self.main = git(self.local, "rev-parse", "HEAD").stdout.strip()
        git(self.local, "push", "origin", "main")
        git(self.local, "checkout", "--orphan", DATA_BRANCH)
        git(self.local, "rm", "-f", "code.py")
        git(self.local, "commit", "-m", "seed")
        self.seed = git(self.local, "rev-parse", "HEAD").stdout.strip()
        git(self.local, "push", "origin", DATA_BRANCH)
        git(self.local, "checkout", "main")

    def test_seed_parity(self):
        self.assertEqual(len(verify_seed(self.local, self.main, self.seed)["matched_paths"]), 7)

    def test_source_tree_rejected(self):
        with self.assertRaisesRegex(ValueError, "unexpected"):
            inventory(self.local, self.main)

    def test_publication_isolated(self):
        p = REPORTS["surge"][0]
        (self.local / p).write_text("new")
        commit = publish_candidate(self.local, "surge", self.seed)
        self.assertEqual(git(self.remote, "rev-parse", DATA_BRANCH).stdout.strip(), commit)
        self.assertEqual(git(self.remote, "rev-parse", "main").stdout.strip(), self.main)
        self.assertEqual(git(self.remote, "show", DATA_BRANCH + ":" + p).stdout, "new")
        self.assertEqual(git(self.remote, "show", DATA_BRANCH + ":" + REPORTS["euler"][0]).stdout, "old")
        with self.assertRaisesRegex(ValueError, "seed parity"):
            verify_seed(self.local, self.main, commit)

    def test_stale_head_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "advanced"):
            publish_candidate(self.local, "surge", self.main)

    def test_no_change(self):
        self.assertIsNone(publish_candidate(self.local, "euler", self.seed))

    def test_symlink_rejected(self):
        p = self.local / REPORTS["euler"][0]
        p.unlink()
        p.symlink_to(self.local / "code.py")
        with self.assertRaisesRegex(ValueError, "invalid generated"):
            publish_candidate(self.local, "euler", self.seed)

    def test_missing_branch_fails_closed(self):
        git(self.local, "push", "origin", "--delete", DATA_BRANCH)
        import subprocess
        with self.assertRaises(subprocess.CalledProcessError):
            publish_candidate(self.local, "surge", self.seed)
        self.assertEqual(git(self.remote, "rev-parse", "main").stdout.strip(), self.main)

    def test_concurrent_movement_detected(self):
        p = REPORTS["surge"][0]
        (self.local / p).write_text("new")
        with patch("surge.report_data_branch.fetch_head", side_effect=[self.seed, self.main]):
            with self.assertRaisesRegex(RuntimeError, "advanced"):
                publish_candidate(self.local, "surge", self.seed)
        self.assertEqual(git(self.remote, "rev-parse", DATA_BRANCH).stdout.strip(), self.seed)

    def test_paired_publication_and_reader_rollback(self):
        from surge.report_source import parity, read, SUMMARY
        from surge.report_publish import publish
        from surge.repository_security import audit, BOT_EMAIL
        git(self.local, "config", "user.email", BOT_EMAIL)

        def api(path, raw=False):
            self.assertTrue(raw)
            prefix = "repos/owner/repo/contents/"
            self.assertTrue(path.startswith(prefix))
            file, ref = path[len(prefix):].split("?ref=")
            import subprocess
            return subprocess.check_output(["git", "-C", str(self.remote), "show", ref+":"+file])

        self.assertEqual(parity("owner/repo", self.main, self.seed, api)["status"], "identical")
        (self.local / SUMMARY).write_text('{"cycle":1}')
        source = publish(self.local, "main", "surge")
        data = publish_candidate(self.local, "surge", self.seed)
        self.assertEqual(parity("owner/repo", source, data, api)["status"], "identical")
        self.assertEqual(audit(self.remote,self.main,source)["status"],"no_anomaly_observed")
        self.assertEqual(read("owner/repo", data, SUMMARY, api), b'{"cycle":1}')
        self.assertEqual(read("owner/repo", source, SUMMARY, api), b'{"cycle":1}')
        self.assertEqual(git(self.remote,"rev-parse","main").stdout.strip(),source)
        self.assertEqual(git(self.remote,"rev-parse",DATA_BRANCH).stdout.strip(),data)
        (self.local / REPORTS["euler"][0]).write_text('{"cycle":1}')
        source2 = publish(self.local,"main","euler")
        data2 = publish_candidate(self.local,"euler",data)
        self.assertEqual(parity("owner/repo",source2,data2,api)["status"],"identical")
        self.assertEqual(parity("owner/repo",source2,data,api)["status"],"mismatch")
        self.assertEqual(audit(self.remote,self.main,source2)["status"],"no_anomaly_observed")
