"""Local Git bundle creation and isolated restore check; no remote provisioning."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True, timeout=300).stdout

def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()

def refs(root):
    return dict(line.split(" ", 1)[::-1] for line in
                git(root, "for-each-ref", "--format=%(objectname) %(refname)").splitlines())

def backup(repo, destination):
    """Export all locally present refs to a new directory outside the source.

    Run from a complete trusted mirror. No credentials, settings, Actions
    artifacts, LFS object contents or untracked files are included.
    """
    repo = Path(repo).resolve()
    destination = Path(destination).resolve()
    if destination == repo or repo in destination.parents:
        raise ValueError("backup must be outside the source repository")
    if destination.exists():
        raise FileExistsError("backup directory must not exist")
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise ValueError("shallow source not accepted")
    expected = refs(repo)
    if "refs/heads/main" not in expected:
        raise ValueError("main branch missing; use a complete mirror")
    git(repo, "fsck", "--full")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp) / "verified"
        stage.mkdir()
        bundle = stage / "repository.bundle"
        git(repo, "bundle", "create", str(bundle), "--all")
        if refs(repo) != expected:
            raise ValueError("source refs changed during export")
        verify = Path(tmp) / "restore.git"
        git(Path(tmp), "init", "--bare", str(verify))
        git(verify, "bundle", "verify", str(bundle))
        git(verify, "fetch", str(bundle), "+refs/*:refs/*")
        git(verify, "fsck", "--full")
        if refs(verify) != expected:
            raise ValueError("restored refs differ from source")
        manifest = {"schema_version": 1, "bundle_sha256": digest(bundle),
                    "size_bytes": bundle.stat().st_size, "refs": expected,
                    "status": "local_restore_verified",
                    "limitations": ["Only locally present Git refs/objects are checked.",
                                    "External location, encryption and independent retention are operator responsibilities.",
                                    "No GitHub settings, secrets, Actions artifacts, LFS payloads or SQLite backup."]}
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
        # Do not overwrite an existing backup.
        destination.mkdir()
        try:
            # Publish the manifest last: its presence is the completion marker.
            bundle.replace(destination / "repository.bundle")
            (stage / "manifest.json").replace(destination / "manifest.json")
        except OSError:
            # Preserve partial evidence; a missing manifest is not a valid backup.
            raise
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--destination", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(backup(a.repo, a.destination), indent=2))

if __name__ == "__main__":
    main()
