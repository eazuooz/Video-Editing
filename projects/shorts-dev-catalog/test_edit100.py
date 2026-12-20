"""Check mobile layout, clock join, subtitle output and frame addressing without rendering a movie."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

import edit100 as e
from layout100 import label, sections, title
from series import D, P, Q, W, sha, read

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(P/'plans/100.json')
        cls.lines=cls.plan['lines']

    def test_sections(self):
        self.assertEqual(self.plan['title'],' '.join(title))
        self.assertEqual(set(sections),{x['shot'] for x in self.lines})
        self.assertEqual(len(sections),48)

    def test_layout(self):
        for item in self.lines:
            canvas=label(item,item)
            self.assertEqual(canvas.size,(1080,2160))
            for lo,hi in [(70,195),(195,287),(287,395)]:
                left,top,right,bottom=canvas.crop((0,lo,1080,hi)).getbbox()
                self.assertLessEqual(abs(left+right-1080),2)
                self.assertGreater(left,85)
                self.assertTrue(0<top<bottom<hi-lo)
            self.assertIsNone(canvas.crop((0,1480,1080,1920)).getbbox())
            l,t,r,b=canvas.crop((0,1920,1080,2160)).getbbox()
            self.assertTrue(96<=l<r<984 and 0<t<b<240)

    def test_ko_en_frames(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as folder:
            cues=[dict(id=i+1,start=i*97,count=97) for i in range(70)]
            with patch.multiple(e,create=True,dest=Path(folder),qa=Path(folder),cues=cues,
                                plan=self.plan,timeline={'frames':70*97}):
                parts=e.captions()
                self.assertEqual(len(parts),70)
                for lang in ('ko','en'):
                    raw=(Path(folder)/(lang+'.srt')).read_text(encoding='utf8').splitlines()
                    self.assertEqual(raw[2::4],[l[lang] for l in self.lines])
                    self.assertTrue(raw[-2].endswith(e.stamp(70*97)))
                self.assertEqual(e.stamp(3601),'00:01:00,017')

    def test_material_rejects_wrong_stamp(self):
        cue=dict(start=14,count=1,id=1,shot='G1',sourcePts=[15])
        with patch.object(e,'gameIndex',{14:dict(id=1,sourcePts=16)},create=True):
            with self.assertRaises(AssertionError):e.material(cue,14)

    def test_paired_view(self):
        s=read(Q/'100/van100-af797288a9d5fac9.json')
        sample=dict(folder=str(W/'van100-af797288a9d5fac9'),hashes=s['frames'])
        cue=dict(start=3,count=1,id=2,shot='D1',views=[['D1',0,0]],clockFrames=[0])
        canvas=label(cue,self.lines[1])
        with patch.multiple(e,create=True,engine=sample,gameIndex={}):
            e.demonstration.cache_clear()
            try:
                frame=e.compose(cue,3,canvas)
                self.assertEqual(frame.crop((48,396,1032,1380)).getbbox(),(0,0,984,984))
                self.assertEqual(frame.crop((0,1920,1080,2160)).tobytes(),
                                 canvas.crop((0,1920,1080,2160)).tobytes())
            finally:
                e.demonstration.cache_clear()

if __name__=='__main__':
    unittest.main()
