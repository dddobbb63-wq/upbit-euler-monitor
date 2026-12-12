"""Guard the collector's event/permission boundary without external dependencies."""
from pathlib import Path
import re
import unittest

class CollectorPermissionTests(unittest.TestCase):
    def setUp(self):
        self.text = (Path(__file__).resolve().parents[1] / ".github/workflows/collect.yml").read_text()
        def job(name):
            match = re.search(r"^  "+re.escape(name)+r":\n(.*?)(?=^  [\w-]+:\n|\Z)", self.text, re.M|re.S)
            self.assertIsNotNone(match, name)
            return match.group(1)
        self.prod = job("scan")
        self.validation = job("scan-validation")

    def test_only_default_branch_production_job_has_contents_write(self):
        self.assertEqual(len(re.findall(r"^\s+contents: write\s*$",self.text,re.M)),1)
        self.assertIn("contents: write", self.prod)
        self.assertIn("github.ref_name == github.event.repository.default_branch", self.prod.splitlines()[1])
        self.assertIn("github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'",self.prod.splitlines()[1])
        self.assertNotIn("pull_request",self.prod.splitlines()[1])

    def test_validation_is_read_only_and_cannot_publish(self):
        self.assertIn("contents: read",self.validation)
        self.assertIn("persist-credentials: false",self.validation)
        self.assertIn("github.event.pull_request.head.repo.full_name == github.repository", self.validation)
        self.assertIn("github.ref_name != github.event.repository.default_branch", self.validation)
        self.assertNotIn("report_publish",self.validation)
        self.assertNotIn("steps.publish",self.validation)
        self.assertNotIn("contents: write",self.validation)

    def test_production_guard_and_named_publication_steps_preserved(self):
        for text in ("needs: recovery-preflight","needs.recovery-preflight.outputs.needed == 'true'",
                     "Publish fresh Surge report","Publish fresh Euler report",
                     "python -m surge.archive record --source git_push","Capture model-selected external context"):
            self.assertIn(text,self.prod)

    def test_validation_retains_collect_and_archive_evidence(self):
        for text in ("Collect and score Surge","Collect and score\n","Save raw snapshot and reports",
                     "python -m surge.archive record --source artifact","Create verified history backup",
                     "Restore history into an empty database","SOURCE_REF: ''"):
            self.assertIn(text,self.validation)

    def test_common_steps_and_action_pins_match(self):
        def common(job):
            return [line.strip() for line in job.splitlines() if re.match(r"^\s+- (name:|uses:)",line)]
        removed = {"- name: Publish fresh Surge report","- name: Publish fresh Euler report",
                   "- name: Capture model-selected external context after production publication",
                   "- name: Retain linked external context separately"}
        # The removed context retention step contains an inline action, not a separate step.
        self.assertEqual([s for s in common(self.prod) if s not in removed],common(self.validation))
