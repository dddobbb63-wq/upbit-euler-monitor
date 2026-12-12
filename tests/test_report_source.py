import json
import unittest
from unittest.mock import Mock, patch
from surge.report_source import resolve, read, bundle, handoff, parity, SUMMARY, SCORES, REPORT_PATHS
from surge.operational_recovery import snapshot

A = "a" * 40
B = "b" * 40
REPO = "owner/repo"

class ReportSourceTests(unittest.TestCase):
    def test_ref_pinned_before_both_reads(self):
        api = Mock(side_effect=[{"sha": A}, b'{}', b'[]'])
        ref = resolve(REPO, "main", api)
        with patch("surge.operational_integrity.publication_integrity", return_value={"status":"consistent"}):
            r = bundle(REPO, ref, 1, api)
        self.assertEqual(r["source_ref"], A)
        self.assertEqual(api.call_args_list[1].args[0], f"repos/{REPO}/contents/{SUMMARY}?ref={A}")
        self.assertEqual(api.call_args_list[2].args[0], f"repos/{REPO}/contents/{SCORES}?ref={A}")

    def test_bad_refs_and_paths_fail_before_api(self):
        api = Mock()
        for ref in ("main", "a"*39, None):
            with self.assertRaises(ValueError):
                read(REPO, ref, SUMMARY, api)
        with self.assertRaises(ValueError):
            read(REPO, A, "surge/core.py", api)
        with self.assertRaises(ValueError):
            resolve(REPO, "../main", api)
        api.assert_not_called()

    def test_no_fallback_on_read_failure(self):
        api = Mock(side_effect=RuntimeError("missing"))
        with self.assertRaises(RuntimeError):
            read(REPO, B, SUMMARY, api)
        api.assert_called_once()

    def test_parity_all_seven_and_mismatch(self):
        api = Mock(return_value=b"same")
        r = parity(REPO,A,B,api)
        self.assertEqual(r["status"],"identical")
        self.assertEqual(set(r["paths"]),set(REPORT_PATHS))
        self.assertFalse(r["promotion_allowed"])
        self.assertEqual(api.call_count,14)
        api = Mock(side_effect=[b"a",b"b"]+[b"x"]*12)
        self.assertEqual(parity(REPO,A,B,api)["status"],"mismatch")

    def test_recovery_same_pinned_ref(self):
        with patch("surge.operational_recovery.api", side_effect=[{"sha": A},b'{"ok":true}']) as api:
            self.assertEqual(snapshot(REPO,"main"),({"ok":True},A))
        self.assertEqual(api.call_args.args[0],f"repos/{REPO}/contents/{SUMMARY}?ref={A}")

    def test_handoff_blocks_inconsistent_reports(self):
        api=Mock(side_effect=[{"default_branch":"main"},{"sha":A}])
        with patch("surge.report_source.bundle", return_value={"publication_integrity":{"status":"degraded"}}):
            with self.assertRaisesRegex(ValueError,"integrity"):
                handoff(REPO,1,api)

    def test_handoff_passes_source_and_checksum(self):
        api=Mock(side_effect=[{"default_branch":"main"},{"sha":A}])
        b={"report":{},"source_sha256":"digest","scores_sha256":"scores",
           "publication_integrity":{"status":"consistent"}}
        with patch("surge.report_source.bundle",return_value=b), patch("surge.gpt_handoff.build",return_value={"status":"hold"}) as build:
            r=handoff(REPO,1,api)
        build.assert_called_once_with({},1,A,"digest")
        self.assertEqual(r["status"],"hold")
        self.assertEqual(r["source_branch"],"main")

    def test_candidate_default_not_accepted(self):
        api=Mock(return_value={"default_branch":"reports-data"})
        with self.assertRaises(ValueError):
            handoff(REPO,1,api)
        api.assert_called_once()
