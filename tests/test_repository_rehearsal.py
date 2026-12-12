import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from surge.external_git_backup import git
from surge.report_source import REPORT_PATHS
from surge.repository_rehearsal import rehearsal

class RepositoryRehearsalTests(unittest.TestCase):
    def test_real_git_fixture_rehearsal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "source"
            git(root,"init","--initial-branch=main",str(repo))
            git(repo,"config","user.name","Test")
            git(repo,"config","user.email","test@example.invalid")
            for p in REPORT_PATHS:
                f=repo/p
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_bytes(b"seed")
            (repo/"code.py").write_text("source")
            git(repo,"add",".")
            git(repo,"commit","-m","seed")
            seed=git(repo,"rev-parse","HEAD").strip()
            (repo/"output/surge_latest.json").write_bytes(b"surge")
            git(repo,"add",".")
            git(repo,"commit","-m","surge")
            surge=git(repo,"rev-parse","HEAD").strip()
            (repo/"output/latest.json").write_bytes(b"euler")
            git(repo,"add",".")
            git(repo,"commit","-m","euler")
            euler=git(repo,"rev-parse","HEAD").strip()
            mirror=root/"mirror.git"
            git(root,"clone","--mirror",str(repo),str(mirror))
            with patch("surge.repository_rehearsal.SEED",seed), patch("surge.repository_rehearsal.SURGE",surge), patch("surge.repository_rehearsal.EULER",euler):
                result=rehearsal(mirror)
            self.assertEqual(result["status"],"rehearsal_passed")
            self.assertEqual(result["backup_status"],"local_restore_verified")
            self.assertEqual([c["matched_files"] for c in result["cycles"]],[7,7])
            self.assertEqual(git(repo,"rev-parse","main").strip(),euler)
