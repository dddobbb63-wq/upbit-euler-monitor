import io
import json
import unittest
from hashlib import sha256
from zipfile import ZipFile
from unittest.mock import Mock
from surge.collector_handoff import PATHS, MANIFEST, identity, unpack, receive, check_fresh

A="a"*40
B="b"*40
E=identity(1,2,A)
def zip_payload(change=None):
    files={p:b"report" for p in PATHS}
    m={"schema":1,**E,"hashes":{p:sha256(v).hexdigest() for p,v in files.items()}}
    files[MANIFEST]=json.dumps(m).encode()
    if change:change(files)
    out=io.BytesIO()
    with ZipFile(out,"w") as z:
        for p,v in files.items():z.writestr(p,v)
    return out.getvalue()

class HandoffTests(unittest.TestCase):
    def test_exact_files_and_hashes(self):
        self.assertEqual(set(unpack(zip_payload(),E)),set(PATHS))
    def test_reject_extra_or_modified_file(self):
        for change in (lambda f:f.update({"../code.py":b"x"}),lambda f:f.update({PATHS[0]:b"x"})):
            with self.assertRaises(ValueError):unpack(zip_payload(change),E)
    def test_reject_other_attempt(self):
        with self.assertRaises(ValueError):unpack(zip_payload(),identity(1,3,A))
    def fixture(self):
        z=zip_payload()
        run={"id":1,"run_attempt":2,"event":"pull_request","head_sha":B,"head_branch":"test",
             "path":"workflow.yml","repository":{"id":3},"head_repository":{"id":3}}
        artifact={"id":4,"expired":False,"name":"collector-handoff-1-2","size_in_bytes":len(z),
                  "digest":"sha256:"+sha256(z).hexdigest(),"workflow_run":{"id":1,"head_sha":B,
                  "head_branch":"test","repository_id":3,"head_repository_id":3}}
        return run,artifact,z
    def read(self,run,a,z):
        return receive("owner/repo",4,3,1,2,B,"test",A,"workflow.yml","pull_request",Mock(side_effect=[run,a,z]))
    def test_metadata_and_zip(self):
        self.assertEqual(set(self.read(*self.fixture())),set(PATHS))
    def test_cross_run_and_repository_rejected(self):
        for key,value in (("id",5),("head_repository_id",8),("head_sha",A)):
            r,a,z=self.fixture();a["workflow_run"][key]=value
            with self.assertRaises(ValueError):self.read(r,a,z)
    def test_wrong_digest_expiry_and_attempt(self):
        for key,value in (("digest","sha256:"+"0"*64),("expired",True),("name","collector-handoff-1-1")):
            r,a,z=self.fixture();a[key]=value
            with self.assertRaises(ValueError):self.read(r,a,z)
    def test_stale_rejected_before_write(self):
        with self.assertRaisesRegex(ValueError,"stale"):
            check_fresh({"output/surge_latest.json":b'{"as_of_utc":"2026-12-01T00:00:00Z"}',
                         "output/surge_all_scores.json":b"[]"},1797000000)
