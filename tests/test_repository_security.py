import subprocess
import tempfile
import unittest
from pathlib import Path
from surge.repository_security import audit, BOT_EMAIL

class RepositorySecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Owner")
        self.git("config", "user.email", "owner@example.invalid")
        self.write("surge/core.py", "original")
        self.write("output/latest.json", "{}")
        self.baseline = self.commit("baseline")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args]).decode().strip()

    def write(self, path, data):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data)

    def commit(self, subject, bot=False):
        self.git("add", "-A")
        email = BOT_EMAIL if bot else "owner@example.invalid"
        self.git("-c", "user.email=" + email, "commit", "-qm", subject)
        return self.git("rev-parse", "HEAD")

    def test_allowed_report(self):
        self.write("output/latest.json", '{"ok":true}')
        self.commit("Update hourly Upbit scan", bot=True)
        r = audit(self.root, self.baseline)
        self.assertEqual(r["status"], "no_anomaly_observed")
        self.assertEqual(r["checked_commits"], 1)

    def test_allowed_backtest_summary(self):
        self.write("output/backtest_summary.json", "{}")
        self.commit("Update hourly Surge report", bot=True)
        self.assertEqual(audit(self.root, self.baseline)["status"], "no_anomaly_observed")

    def test_bot_source_mutation(self):
        self.write("surge/core.py", "changed")
        self.commit("Update hourly Upbit scan", bot=True)
        r = audit(self.root, self.baseline)
        self.assertIn("unexpected_automation_paths", r["findings"][0]["reasons"])

    def test_allowed_path_deletion(self):
        (self.root / "output/latest.json").unlink()
        self.commit("Update hourly Upbit scan", bot=True)
        self.assertIn("automation_deleted_paths",
                      audit(self.root, self.baseline)["findings"][0]["reasons"])

    def test_claimed_publication_by_other_identity(self):
        self.write("output/latest.json", '{"ok":false}')
        self.commit("Update hourly Upbit scan")
        self.assertIn("publication_identity_mismatch",
                      audit(self.root, self.baseline)["findings"][0]["reasons"])

    def test_baseline_missing(self):
        self.assertEqual(audit(self.root, "f" * 40)["findings"][0]["reason"],
                         "baseline_not_on_first_parent")

    def test_unknown_bot_subject(self):
        self.write("output/latest.json", '{"ok":false}')
        self.commit("unrecognized", bot=True)
        self.assertIn("unexpected_automation_subject",
                      audit(self.root, self.baseline)["findings"][0]["reasons"])

    def test_owner_source_update_not_authenticated(self):
        self.write("surge/core.py", "new")
        self.commit("normal development")
        r = audit(self.root, self.baseline)
        self.assertEqual(r["status"], "no_anomaly_observed")
        self.assertIn("spoofable", " ".join(r["limitations"]))

if __name__ == "__main__":
    unittest.main()
