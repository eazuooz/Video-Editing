import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import paired106 as pair


class LocalPair(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(dir=pair.W)
        self.addCleanup(temp.cleanup)
        self.qa=Path(temp.name)/('edition-'+'a'*20)
        self.qa.mkdir()
        self.first=self.qa/'preview-check.json'
        self.first.write_bytes(b'sample')
        self.sig=pair.sha(self.first)

    def test_complete_preview_only(self):
        job=dict(plan=pair.PLAN,frames=7600)
        doc=dict(n=106,reviewed=list(range(1,63)),holds=[],humanApproved=False,
                 encoded=False,localReviewOnly=True,notes=['test'],mixListening=True,
                 inputs='ok',**job)
        pair.review(doc,job,{'inputs':'ok'})
        for field,value in [('inputs','changed'),('mixListening',False),('reviewed',doc['reviewed'][:-1]),
                            ('holds',['gap']),('plan','wrong'),('frames',7500),('humanApproved',True)]:
            with self.subTest(field=field),self.assertRaises((AssertionError,ValueError,RuntimeError)):
                pair.review(dict(doc,**{field:value}),job,{'inputs':'ok'})

    def test_commands_bind_to_previous_receipt(self):
        self.assertEqual(pair.arguments(0,self.first)[-2:],[pair.P/'focus106.py','encode'])
        for i,name,arg in ((1,'verify106','--verify'),(2,'readback106','--mix')):
            self.assertEqual(pair.arguments(i,self.first)[-3:],[pair.P/(name+'.py'),arg,self.sig])

    @patch.object(pair.subprocess,'Popen')
    def test_no_launch_without_clear_or_on_partial(self,child):
        with patch.object(pair.assembly,'clear',return_value=False):
            self.assertFalse(pair.run_stage(self.qa,0,self.sig,None,None))
            self.assertEqual(list(self.qa.iterdir()),[self.first])
        for name in ('encoded.json','pair-0-started.json'):
            f=self.qa/name
            f.write_bytes(b'partial')
            with self.assertRaises((AssertionError,ValueError,RuntimeError)):
                pair.run_stage(self.qa,0,self.sig,None,None)
            f.unlink()
        child.assert_not_called()

    @patch.object(pair.subprocess,'Popen')
    def test_finished_never_runs_again_or_ignores_drift(self,child):
        out=self.qa/'encoded.json'
        out.write_bytes(b'output')
        marker=self.qa/'pair-0-started.json'
        item=dict(preview=self.sig,input=self.sig,program=pair.sha(pair.P/'focus106.py'))
        pair.assembly.base.write_once(marker,dict(inputs=item))
        pair.assembly.base.write_once(self.qa/'pair-0-finished.json',
                                      dict(start=pair.sha(marker),output=pair.sha(out)))
        self.assertTrue(pair.run_stage(self.qa,0,self.sig,None,None))
        out.write_bytes(b'changed')
        with self.assertRaises((AssertionError,ValueError,RuntimeError)):
            pair.run_stage(self.qa,0,self.sig,None,None)
        child.assert_not_called()

    def test_incomplete_readback(self):
        (self.qa/'mix-readback').mkdir()
        with self.assertRaises((AssertionError,ValueError,RuntimeError)):
            pair.clean(self.qa,2)


if __name__=='__main__':
    unittest.main()
