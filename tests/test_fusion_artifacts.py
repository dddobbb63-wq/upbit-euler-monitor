import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime,timezone

from surge.fusion_artifacts import assemble, load_artifact, receipt, digest, atomic_json

T=1700006400

class FusionArtifactTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def zip(self,group,entries):
        with ZipFile(self.root/(group+'.zip'),'w') as z:
            for name,value in entries:
                z.writestr(name,json.dumps(value))
    def test_exact_members_and_hash(self):
        obj={'schema_version':'futures-0.1'}
        self.zip('futures',[('futures_latest.json',obj)])
        got=load_artifact(self.root/'futures.zip','futures')
        self.assertEqual(got['binance'],(obj,digest(json.dumps(obj).encode())))
    def test_unexpected_path_rejected(self):
        self.zip('spot',[('../cross_latest.json',{})])
        with self.assertRaises(ValueError):
            load_artifact(self.root/'spot.zip','spot')
    def test_wrong_group_rejected(self):
        self.zip('flow',[('futures_latest.json',{})])
        with self.assertRaises(ValueError):
            load_artifact(self.root/'flow.zip','flow')
    def test_missing_sources_explicit(self):
        result=assemble(self.root,{},'42','1','branch-main','schedule',T)
        self.assertEqual(result['status'],'insufficient_data')
        self.assertEqual(result['provenance']['sources'],{})
    def test_invalid_artifact_id(self):
        with self.assertRaises(ValueError):
            assemble(self.root,{'spot':'../a'},'42','1','branch-main','schedule',T)
    def test_receipt_matches_report(self):
        report=assemble(self.root,{},'42','1','pr-2','pull_request',T)
        path=self.root/'report.json'
        atomic_json(path,report)
        result=receipt(path,'123',T+1)
        self.assertEqual(result['report_sha256'],digest(path.read_bytes()))
        self.assertEqual(result['scope'],'pr-2')
        self.assertEqual(result['status'],'insufficient_data')
        self.assertEqual(result['publication_confirmed_utc'],datetime.fromtimestamp(T+1,timezone.utc).isoformat())
        with self.assertRaises(ValueError):
            receipt(path,'123',T-1)
    def test_source_provenance(self):
        obj={'schema_version':'okx-flow-0.1'}
        self.zip('flow',[('okx_flow.json',obj)])
        result=assemble(self.root,{'flow':'123'},'42','1','branch-main','schedule',T)
        self.assertEqual(result['provenance']['sources']['flow']['artifact_id'],'123')
        self.assertEqual(result['provenance']['sources']['flow']['sha256'],digest(json.dumps(obj).encode()))

if __name__=='__main__':
    unittest.main()
