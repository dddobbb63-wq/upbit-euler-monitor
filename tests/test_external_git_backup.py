import tempfile
import unittest
from pathlib import Path
from surge.external_git_backup import backup, digest, git

class ExternalGitBackupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        git(self.root, "init", "--initial-branch=main", str(self.repo))
        git(self.repo, "config", "user.email", "test@example.invalid")
        git(self.repo, "config", "user.name", "Test")
        (self.repo / "data").write_text("sample")
        git(self.repo, "add", "data")
        git(self.repo, "commit", "-m", "seed")
        git(self.repo, "branch", "reports-data")
        git(self.repo, "tag", "checkpoint")

    def test_bundle_verified_in_fresh_repo(self):
        dest = self.root / "outside"
        result = backup(self.repo, dest)
        self.assertEqual(result["status"], "local_restore_verified")
        self.assertEqual(set(result["refs"]), {"refs/heads/main","refs/heads/reports-data","refs/tags/checkpoint"})
        self.assertEqual(digest(dest / "repository.bundle"), result["bundle_sha256"])

    def test_existing_destination_rejected(self):
        dest = self.root / "existing"
        dest.mkdir()
        with self.assertRaises(FileExistsError):
            backup(self.repo, dest)

    def test_inside_source_rejected(self):
        with self.assertRaises(ValueError):
            backup(self.repo, self.repo / "backup")

    def test_missing_main_rejected(self):
        git(self.repo, "branch", "-m", "other")
        with self.assertRaisesRegex(ValueError, "main"):
            backup(self.repo, self.root / "outside")
