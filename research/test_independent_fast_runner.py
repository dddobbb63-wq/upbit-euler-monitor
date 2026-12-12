import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from research.independent_fast_runner import run,verify_capture
from research.domestic_fast import cutoff_at

class IndependentRunnerTests(unittest.TestCase):
    def test_capture_isolated_no_publish_and_duplicate_window(self):
        with TemporaryDirectory() as d:
            root=Path(d)/"out";repo=Path(d)/"repo";repo.mkdir()
            now=1796986200+20
            def invoke(cmd,**kw):
                if cmd[0]=="git":
                    return Mock(stdout="a"*40 if cmd[-1]=="HEAD" else "")
                self.assertEqual(cmd[1:],["-m","research.domestic_fast"])
                self.assertEqual(kw["env"]["DOMESTIC_FAST_ALIGN_NEXT"],"1")
                self.assertEqual(kw["env"]["PYTHONPATH"],str(repo))
                p=kw["cwd"]/"domestic-fast-output";p.mkdir()
                (p/"prediction.json").write_text(json.dumps({"status":"ready","cutoff":cutoff_at(now)}))
                (p/"snapshot.json").write_text(json.dumps({"cutoff":cutoff_at(now)}))
                return Mock(returncode=0)
            r=run(root,repo,invoke,lambda:now)
            self.assertEqual(r["status"],"ready")
            self.assertFalse(r["promotion_allowed"])
            self.assertTrue((Path(r["output_dir"])/"manifest.json").is_file())
            self.assertEqual(run(root,repo,invoke,lambda:now)["status"],"window_already_attempted")
            work=Path(r["output_dir"])
            self.assertTrue(verify_capture(work,r))
            self.assertFalse(r["independent_receipt_verified"])
            (work/"domestic-fast-output"/"snapshot.json").write_text("{}")
            with self.assertRaises(ValueError):verify_capture(work,r)
    def test_reject_dirty_checkout(self):
        with TemporaryDirectory() as d:
            root=Path(d)/"out";repo=Path(d)/"repo";repo.mkdir()
            invoke=Mock(side_effect=[Mock(stdout="a"*40),Mock(stdout=" M research/domestic_fast.py")])
            with self.assertRaises(ValueError):run(root,repo,invoke)
            self.assertEqual(invoke.call_count,2)
    def test_missing_snapshot_is_not_ready(self):
        with TemporaryDirectory() as d:
            root=Path(d)/"out";repo=Path(d)/"repo";repo.mkdir()
            def invoke(cmd,**kw):
                if cmd[0]=="git":return Mock(stdout="a"*40 if cmd[-1]=="HEAD" else "")
                p=kw["cwd"]/"domestic-fast-output";p.mkdir()
                (p/"prediction.json").write_text(json.dumps({"status":"ready","cutoff":0}))
                return Mock(returncode=0)
            r=run(root,repo,invoke,lambda:1796986200)
            self.assertEqual(r["status"],"invalid_capture")
            self.assertNotIn("file_integrity",r)

    def test_reject_untracked_checkout(self):
        with TemporaryDirectory() as d:
            root=Path(d)/"out";repo=Path(d)/"repo";repo.mkdir()
            invoke=Mock(side_effect=[Mock(stdout="a"*40),Mock(stdout="?? research/surge.py")])
            with self.assertRaises(ValueError):run(root,repo,invoke)
            self.assertIn("--untracked-files=all",invoke.call_args.args[0])

    def test_reject_output_inside_checkout(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):run(Path(d)/"out",Path(d))
if __name__=="__main__":unittest.main()
