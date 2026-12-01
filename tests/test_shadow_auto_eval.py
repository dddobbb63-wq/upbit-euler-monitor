import unittest
from unittest.mock import patch
from io import BytesIO
from hashlib import sha256
import zipfile
from surge.shadow_auto_eval import choose_earliest,members,runs,download,PRED_PATH

class AutoEvalTests(unittest.TestCase):
    def test_dedupe_earliest_independent_of_results(self):
        def p(t,pub,i):return {'report':{'as_of':t},'receipt':{'published_at':pub,'artifact_id':i}}
        a,b,c=p(0,9,4),p(0,8,5),p(3600,10,6)
        self.assertEqual(choose_earliest([a,c,b]),[b,c])
    def test_member_bounds_and_extra_paths(self):
        z=BytesIO()
        with zipfile.ZipFile(z,'w') as a:a.writestr('prediction.json','{}')
        self.assertEqual(members(z.getvalue(),{'prediction.json':2}),{'prediction.json':b'{}'})
        with self.assertRaises(ValueError):members(z.getvalue(),{'prediction.json':1})
        with self.assertRaises(ValueError):members(z.getvalue(),{'../prediction.json':2})
    @patch('surge.shadow_auto_eval.api')
    def test_only_successful_main_same_repo(self,api):
        r=dict(conclusion='success',event='schedule',head_branch='main',repository={'id':1},head_repository={'id':1},path=PRED_PATH)
        api.return_value={'workflow_runs':[r,dict(r,event='pull_request'),dict(r,head_repository={'id':2}),dict(r,path='other.yml'),dict(r,head_branch='test')]}
        self.assertEqual(runs('a/b','shadow-prospective.yml','main',1,PRED_PATH,48),[r])
    @patch('surge.shadow_auto_eval.api')
    def test_artifact_digest_and_identity(self,api):
        run={'id':1,'head_sha':'a'*40,'head_branch':'main'}
        a={'id':2,'name':'x','size_in_bytes':3,'expired':False,'digest':'sha256:'+sha256(b'abc').hexdigest(),
           'workflow_run':{'id':1,'repository_id':3,'head_repository_id':3,'head_sha':'a'*40,'head_branch':'main'}}
        api.side_effect=[a,b'abc']
        self.assertEqual(download('a/b',a,run,3,10),(a,b'abc'))
        api.side_effect=[a,b'abd']
        with self.assertRaises(ValueError):download('a/b',a,run,3,10)
        api.side_effect=[dict(a,workflow_run=dict(a['workflow_run'],id=2))]
        with self.assertRaises(ValueError):download('a/b',a,run,3,10)
