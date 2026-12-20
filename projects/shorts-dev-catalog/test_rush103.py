"""Check flight timing and the new-folder-only pair writer. No media I/O."""
from hashlib import sha256
import unittest
from unittest.mock import MagicMock, patch

import rush103 as r
import test_cue103 as fixture


class FlightPanels(unittest.TestCase):
    def setUp(self):
        args = fixture.fixture()
        self.plan,self.limits = args[0],args[-1]
        self.job,_ = r.cue.build(*args)
        self.rows = r.layout(self.plan,self.job,self.limits)

    def test_full_coverage_with_two_cues_for_g3(self):
        self.assertEqual(len(self.rows),630)
        self.assertEqual(len({p['file'] for p in self.rows}),630)
        self.assertEqual(len({p['sourcePts'] for p in self.rows}),315)
        for k,total in [('G1',105),('G2',90),('G3',120)]:
            entries = [p for p in self.rows if p['shot']==k]
            self.assertEqual([e['sourceIndex'] for e in entries],[i//2 for i in range(2*total)])
            self.assertEqual([p['sourcePts'] for p in entries[::2]],self.limits['shots'][k]['pts'])
            self.assertEqual([p['frame'] for p in entries],list(range(entries[0]['frame'],entries[0]['frame']+2*total)))
        i = next(j for j,row in enumerate(self.rows) if row['id']==55)
        prev,nxt = self.rows[i-1:i+1]
        self.assertEqual((prev['id'],prev['shot'],nxt['shot']),(54,'G3','G3'))
        self.assertEqual(nxt['sourceIndex'],prev['sourceIndex']+1)
        self.assertEqual(nxt['sourcePts']-prev['sourcePts'],3000)
        self.assertEqual(self.rows[-1]['sourceIndex'],119)
        self.assertEqual(self.rows[-1]['frame']+1,self.job['frames'])

    def test_reject_offset_restart_crop_or_audio(self):
        g3 = self.job['cues'][-1]
        for obj,key,bad in [(g3,'sourceOffset',0),(g3,'sourcePts',self.job['cues'][-2]['sourcePts']),
                            (g3,'scale','1/1000'),(g3,'start',g3['start']+1),(g3,'count',g3['count']-1),
                            (self.plan['gameShots']['G1'],'sourceAudio',True),
                            (self.plan['gameShots']['G3']['cuts'][0],'viewport',[0,0,720,720]),
                            (self.plan['gameShots']['G2'],'clip','other')]:
            with self.subTest(key=key),patch.dict(obj,{key:bad}),self.assertRaises(ValueError):
                r.layout(self.plan,self.job,self.limits)

    def test_gate_changes_are_rejected(self):
        job = dict(plan='a',voice='b',audit='c',scoreSha='d')
        gate = dict(job,n=103,reviewed=list(range(1,56)),holds=[],listened=True,acceptedRaw=True,timing='t')
        r.check_gate(gate,job,'t','a','b')
        for name,value in dict(timing='x',n=100,plan='x',voice='x',audit='x',scoreSha='x',
                               reviewed=[1],holds=[14],listened=False,acceptedRaw=False).items():
            with self.subTest(field=name),self.assertRaises(ValueError):
                r.check_gate(dict(gate,**{name:value}),job,'t','a','b')

    def test_pair_paths_cannot_escape_the_batch(self):
        root = r.W/'rush103-unit-test'
        a,b = self.rows[:2]
        self.assertEqual(r.paired_paths(root,a,b),(root/'000000.jpg',root/'000001.jpg'))
        for folder,bad in [(r.W,b),(r.BASE/'rush103-test',b),(r.W/'film103-x',b),
                           (root,dict(b,file='../000001.jpg')),(root,dict(b,sourceIndex=10)),
                           (root,dict(b,id=2)),(root,dict(b,sourcePts=1))]:
            with self.subTest(folder=folder),self.assertRaises(ValueError):
                r.paired_paths(folder,a,bad)

    def test_only_the_second_new_entry_links_to_the_first(self):
        first,second = MagicMock(),MagicMock()
        first.stat.side_effect = [MagicMock(st_nlink=1),MagicMock(st_nlink=2)]
        first.samefile.return_value = True
        data = b'synthetic pair'
        digest = sha256(data).hexdigest()
        with patch.object(r,'paired_paths',return_value=(first,second)), \
             patch.object(r.os.path,'lexists',return_value=False) as exists, \
             patch.object(r.os,'link') as link, patch.object(r,'sha',return_value=digest) as hashed:
            self.assertEqual(r.write_pair(None,{}, {},data),digest)
            first.open.assert_called_once_with('xb')
            second.open.assert_not_called()
            link.assert_called_once_with(first,second)
            self.assertEqual(hashed.call_args_list[-1].args,(second,))
            exists.return_value = True
            with self.assertRaises(FileExistsError):
                r.write_pair(None,{}, {},data)
            link.assert_called_once()


if __name__=='__main__':
    unittest.main()
