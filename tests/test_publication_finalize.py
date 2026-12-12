import unittest
from unittest.mock import Mock,patch
from surge.publication_finalize import receipt,verify,finalize
from surge.split_publication_evidence import evidence,JOBS,STEPS
from surge.collector_handoff import identity
from surge.report_publish import REPORTS
from surge.market import utc

A="a"*40
B="b"*40
C="c"*40
E=identity(1,2,A)
AT="2026-12-01T08:25:00Z"
NOW=utc("2026-12-01T08:30:00Z").timestamp()
DATA={p:b"report" for p in REPORTS["surge"]}
DATA["output/surge_latest.json"]=b'{"available_at_utc":"2026-12-01T08:24:00Z"}'
DATA["output/surge_all_scores.json"]=b"[]"

class FinalizeTests(unittest.TestCase):
    def request(self,corrupt=False,ancestor=True):
        def api(path,raw=False):
            if "/commits/" in path:return {"sha":C}
            if "/compare/" in path:
                base=path.split("/compare/")[1].split("...")[0]
                return {"status":"ahead" if ancestor else "diverged","merge_base_commit":{"sha":base}}
            name=path.split("/contents/")[1].split("?")[0]
            return b"bad" if corrupt else DATA[name]
        return api
    @patch("surge.publication_finalize.publication_integrity",return_value={"status":"consistent"})
    def test_receipt_verified(self,integrity):
        item=receipt(E,"surge",B,AT,DATA)
        self.assertEqual(verify("a/b","main",E,item,NOW,self.request()),DATA)
    @patch("surge.publication_finalize.publication_integrity",return_value={"status":"consistent"})
    def test_reject_digest_ancestry_attempt_and_future(self,integrity):
        item=receipt(E,"surge",B,AT,DATA)
        for i,request in ((item,self.request(corrupt=True)),(item,self.request(ancestor=False)),
                          ({**item,"attempt":3},self.request()),({**item,"acknowledged_at_utc":"2026-12-01T08:31:00Z"},self.request())):
            with self.assertRaises(ValueError):verify("a/b","main",E,i,NOW,request)
    @patch("surge.publication_finalize.acknowledge",return_value=True)
    @patch("surge.publication_finalize.build",return_value={"status":"hold"})
    @patch("surge.publication_finalize.publication_integrity",return_value={"status":"consistent"})
    def test_finalize_preserves_ack_time_and_gpt_hold(self,integrity,build,ack):
        item=receipt(E,"surge",B,AT,DATA)
        result=finalize("a/b","main",E,item,NOW,"db",self.request())
        self.assertEqual(result["gpt_handoff"]["status"],"hold")
        self.assertEqual(ack.call_args.args[2:],("git_push",B,utc(AT)))
    @patch("surge.publication_finalize.acknowledge")
    def test_no_archive_on_invalid_receipt(self,ack):
        with self.assertRaises(ValueError):
            finalize("a/b","main",E,receipt(E,"surge",B,AT,DATA),NOW,"db",self.request(corrupt=True))
        ack.assert_not_called()

class SplitEvidenceTests(unittest.TestCase):
    def fixture(self):
        run={"status":"completed","conclusion":"success","run_started_at":"2026-12-01T08:20:00Z","updated_at":"2026-12-01T08:29:00Z"}
        intervals=[("21","24"),("25","26"),("27","28")]
        jobs=[{"name":name,"conclusion":"success","steps":[{"name":step,"conclusion":"success","started_at":f"2026-12-01T08:{a}:00Z","completed_at":f"2026-12-01T08:{b}:00Z"}]} for name,step,(a,b) in zip(JOBS,STEPS,intervals)]
        return run,jobs
    def test_valid_split(self):
        r,j=self.fixture()
        self.assertEqual(evidence({"available_at_utc":"2026-12-01T08:23:00Z"},j,r,NOW),"split_steps_confirmed")
    def test_missing_duplicate_failed_and_out_of_order(self):
        r,j=self.fixture();report={"available_at_utc":"2026-12-01T08:23:00Z"}
        for jobs in (j[:2],j+[j[1]],[j[0],{**j[1],"conclusion":"failure"},j[2]]):
            self.assertNotEqual(evidence(report,jobs,r,NOW),"split_steps_confirmed")
        j[1]["steps"][0]["started_at"]="2026-12-01T08:22:00Z"
        self.assertEqual(evidence(report,j,r,NOW),"publication_chronology_invalid")
