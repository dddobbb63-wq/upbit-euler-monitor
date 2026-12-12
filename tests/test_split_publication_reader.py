import json
import unittest
from unittest.mock import patch,Mock
from surge.split_publication_reader import confirmed
from surge.split_publication_evidence import JOBS,STEPS
from surge.shadow_trigger import decide
from surge.market import utc
from surge.report_publish import REPORTS

A="a"*40; B="b"*40
T=utc("2026-12-01T08:30:00Z").timestamp()
R={"as_of_utc":"2026-12-01T08:00:00Z","available_at_utc":"2026-12-01T08:23:00Z"}
RUN={"id":1,"run_attempt":2,"head_sha":A,"head_branch":"main","path":".github/workflows/collect.yml","event":"schedule","repository":{"id":3},"head_repository":{"id":3},"status":"completed","conclusion":"success","run_started_at":"2026-12-01T08:20:00Z","updated_at":"2026-12-01T08:29:00Z"}
JS=[{"name":n,"conclusion":"success","steps":[{"name":s,"conclusion":"success","started_at":f"2026-12-01T08:{a}:00Z","completed_at":f"2026-12-01T08:{b}:00Z"}]} for n,s,(a,b) in zip(JOBS,STEPS,[("21","24"),("25","26"),("27","28")])]
DATA={p:b"report" for p in REPORTS["surge"]}
DATA["output/surge_latest.json"]=json.dumps(R).encode()
class SplitReaderTests(unittest.TestCase):
    def test_missing_receipt_fails(self):
        req=Mock(return_value={"total_count":0,"artifacts":[]})
        self.assertFalse(confirmed("a/b","main",RUN,JS,B,R,T,req))
    def test_pr_never_accepted(self):
        req=Mock()
        self.assertFalse(confirmed("a/b","main",{**RUN,"event":"pull_request"},JS,B,R,T,req))
        req.assert_not_called()
    @patch("surge.split_publication_reader.read",side_effect=lambda repo,ref,p,request:DATA[p])
    @patch("surge.split_publication_reader.verify",return_value=DATA)
    @patch("surge.split_publication_reader.members",return_value={"receipt.json":b'{"kind":"surge","acknowledged_at_utc":"2026-12-01T08:25:30Z"}'})
    @patch("surge.split_publication_reader.stage_zip",return_value=b"zip")
    def test_matching_current_snapshot_required(self,z,m,v,read):
        req=Mock(return_value={"total_count":1,"artifacts":[{"name":"writer-receipt-1-2","id":4,"expired":False}]})
        self.assertTrue(confirmed("a/b","main",RUN,JS,B,R,T,req))
        read.side_effect=lambda *args:b"changed"
        self.assertFalse(confirmed("a/b","main",RUN,JS,B,R,T,req))
    def test_shadow_fails_closed_for_split(self):
        self.assertEqual(decide(R,RUN,JS,False,T),"split_publication_not_confirmed")
        self.assertEqual(decide(R,RUN,JS,False,T,True),"dispatch_shadow")
