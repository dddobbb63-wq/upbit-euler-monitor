import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from surge.report_publish import publish,git,REPORTS

class ReportPublishTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.remote=self.root/'remote.git'
        self.local=self.root/'local'
        self.other=self.root/'other'
        git(self.root,'init','--bare','--initial-branch=main',str(self.remote))
        git(self.root,'clone',str(self.remote),str(self.local))
        self.config(self.local)
        for p in REPORTS['surge']+REPORTS['euler']:
            f=self.local/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text('old')
        (self.local/'code.py').write_text('original')
        git(self.local,'add','.')
        git(self.local,'commit','-m','Initial')
        git(self.local,'push','origin','main')
        git(self.root,'clone',str(self.remote),str(self.other))
        self.config(self.other)
    def config(self,root):
        git(root,'config','user.name','Test')
        git(root,'config','user.email','test@example.com')
    def external_change(self,path,value):
        (self.other/path).write_text(value)
        git(self.other,'add','--',path)
        git(self.other,'commit','-m','Concurrent update')
        git(self.other,'push','origin','main')
    def test_code_merge_preserved_and_report_only(self):
        self.external_change('code.py','new code')
        (self.local/REPORTS['surge'][0]).write_text('new report')
        old_head=git(self.local,'rev-parse','HEAD').stdout.strip()
        sha=publish(self.local,'main','surge')
        self.assertIsNotNone(sha)
        self.assertEqual(git(self.remote,'show','main:code.py').stdout,'new code')
        self.assertEqual(git(self.remote,'show','main:'+REPORTS['surge'][0]).stdout,'new report')
        self.assertEqual(git(self.local,'rev-parse','HEAD').stdout.strip(),old_head)
        self.assertEqual((self.local/'code.py').read_text(),'original')
        # Legacy publication uses the same old checkout without overwriting Surge.
        (self.local/REPORTS['euler'][0]).write_text('new euler')
        publish(self.local,'main','euler')
        self.assertEqual(git(self.remote,'show','main:'+REPORTS['surge'][0]).stdout,'new report')
        self.assertEqual(git(self.remote,'show','main:'+REPORTS['euler'][0]).stdout,'new euler')
    def test_same_report_remote_change_rejected(self):
        p=REPORTS['surge'][0]
        self.external_change(p,'other report')
        (self.local/p).write_text('local report')
        with self.assertRaisesRegex(RuntimeError,'refusing overwrite'):
            publish(self.local,'main','surge')
        self.assertEqual(git(self.remote,'show','main:'+p).stdout,'other report')
    def test_no_change_not_acknowledged(self):
        self.assertIsNone(publish(self.local,'main','surge'))
    def test_remote_movement_between_fetch_and_push(self):
        p=REPORTS['surge'][0];(self.local/p).write_text('new report')
        calls=[]
        def racing(root,*args,**kwargs):
            if args[:2]==('push','origin') and str(root)!=str(self.other):
                calls.append(args)
                if len(calls)==1:self.external_change('code.py','raced code')
            return git(root,*args,**kwargs)
        with patch('surge.report_publish.git',side_effect=racing):
            self.assertIsNotNone(publish(self.local,'main','surge'))
        self.assertEqual(len(calls),2)
        self.assertEqual(git(self.remote,'show','main:code.py').stdout,'raced code')
        self.assertEqual(git(self.remote,'show','main:'+p).stdout,'new report')

if __name__=='__main__':unittest.main()
