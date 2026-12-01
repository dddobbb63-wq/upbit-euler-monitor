import unittest
from unittest.mock import patch
from surge.shadow_ledger_eval import ledger_entries,parse_record
from surge.shadow_ledger import prediction_record
from surge.shadow_receipts import MODEL_SHA
from io import BytesIO
from hashlib import sha256
import zipfile,json

class LedgerEvalTests(unittest.TestCase):
    @patch('surge.shadow_ledger_eval.api')
    def test_pins_tree_and_rejects_truncation(self,api):
        api.side_effect=[{'object':{'sha':'a'*40}},{'truncated':False,'tree':[]}]
        self.assertEqual(ledger_entries('a/b'),('a'*40,[]))
        self.assertIn('a'*40,api.call_args.args[0])
        api.side_effect=[{'object':{'sha':'a'*40}},{'truncated':True,'tree':[]}]
        with self.assertRaises(ValueError):ledger_entries('a/b')
    @patch('surge.shadow_ledger_eval.api')
    def test_rejects_unexpected_path(self,api):
        api.side_effect=[{'object':{'sha':'a'*40}},{'tree':[{'path':'ledger/v1/predictions/other.json','type':'blob','mode':'100644','size':1}]}]
        with self.assertRaises(ValueError):ledger_entries('a/b')
    def test_diagnostic_is_not_prediction_and_tampering_rejected(self):
        z=BytesIO()
        with zipfile.ZipFile(z,'w') as f:f.writestr('prediction.json',json.dumps({'status':'stale_source'}))
        raw=z.getvalue()
        run={'id':1,'run_attempt':1,'event':'schedule','head_sha':'a'*40,'head_branch':'main',
             'path':'.github/workflows/shadow-prospective.yml','conclusion':'success','run_started_at':'2026-12-01T10:00:00Z'}
        a={'id':2,'name':'shadow-prediction-1-1','created_at':'2026-12-01T10:01:00Z','digest':'sha256:'+sha256(raw).hexdigest(),
           'workflow_run':{'id':1,'repository_id':3,'head_repository_id':3,'head_branch':'main','head_sha':'a'*40}}
        data=prediction_record(a,run,raw)
        self.assertIsNone(parse_record(data,2,'main',3,1796200000))
        with self.assertRaises(ValueError):parse_record(data,2,'main',4,1796200000)
        d=json.loads(data);d['report_status']='ready_for_receipt'
        with self.assertRaises(ValueError):parse_record(json.dumps(d).encode(),2,'main',3,1796200000)
