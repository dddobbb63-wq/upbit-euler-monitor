"""Stage report-only branch migration; not wired into the live collector."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from surge.report_publish import git, fetch_head, REPORTS, MESSAGES

DATA_BRANCH = "reports-data"
ALLOWED = frozenset(p for paths in REPORTS.values() for p in paths)

def sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
        raise ValueError("expected full commit SHA")
    return value

def inventory(root, ref):
    sha(ref)
    entries = git(root, "ls-tree", "-r", "-z", ref).stdout
    result = {}
    for entry in entries.split("\0"):
        if not entry:
            continue
        info, path = entry.split("\t", 1)
        mode, typ, oid = info.split()
        if mode != "100644" or typ != "blob" or path not in ALLOWED:
            raise ValueError("unexpected data branch entry: " + path)
        result[path] = oid
    if set(result) != ALLOWED:
        raise ValueError("incomplete data branch")
    return result

def verify_seed(root, source, data):
    """Require all seven seed blobs to match one explicitly chosen source commit."""
    sha(source)
    actual = inventory(root, data)
    for path, oid in actual.items():
        record = git(root, "ls-tree", source, "--", path).stdout.strip()
        if record != "100644 blob " + oid + "\t" + path:
            raise ValueError("seed parity failure: " + path)
    return {"source_commit": source, "data_commit": data, "matched_paths": sorted(actual)}

def publish_candidate(root, kind, expected_head):
    """Opt-in non-force write to a pre-existing report-only ref, never main.

    Caller must obtain expected_head before collection. On conflict the caller
    must discard/recollect, not refresh the lease and reuse an old payload.
    No production caller is enabled by this module.
    """
    sha(expected_head)
    root = Path(root).resolve()
    paths = REPORTS[kind]
    payload = {}
    for path in paths:
        f = root / path
        if not f.is_file() or f.is_symlink() or f.resolve() != f:
            raise ValueError("invalid generated report: " + path)
        payload[path] = f.read_bytes()
    if fetch_head(root, DATA_BRANCH) != expected_head:
        raise RuntimeError("data branch advanced; discard and recollect")
    inventory(root, expected_head)
    with TemporaryDirectory() as tmp:
        work = Path(tmp) / "publish"
        git(root, "worktree", "add", "--detach", str(work), expected_head)
        try:
            for path, data in payload.items():
                (work / path).write_bytes(data)
            git(work, "add", "--", *paths)
            diff = git(work, "diff", "--cached", "--quiet", check=False)
            if diff.returncode == 0:
                return None
            if diff.returncode != 1:
                raise RuntimeError("cannot inspect staged data")
            git(work, "commit", "-m", MESSAGES[kind])
            commit = git(work, "rev-parse", "HEAD").stdout.strip()
            inventory(work, commit)
            # No force, no implicit branch creation, no retry with a new base.
            if fetch_head(root, DATA_BRANCH) != expected_head:
                raise RuntimeError("data branch advanced; discard and recollect")
            pushed = git(work, "push", "origin", "HEAD:refs/heads/" + DATA_BRANCH, check=False)
            if pushed.returncode != 0:
                raise RuntimeError("data publication not acknowledged; inspect remote before retry")
            return commit
        finally:
            git(root, "worktree", "remove", "--force", str(work))
