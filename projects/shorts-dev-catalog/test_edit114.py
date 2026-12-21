import unittest
from PIL import Image
import edit114 as e
from series import read,P,W
import json


class Edit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=read(e.ROOT/read(e.native.film.INPUT)['parameters']['timingPath'])
        cls.cues=cls.job['cues']
        cls.lines=read(P/'plans/114.json')['lines']

    def test_text(self):
        seg=e.cut.segments(self.lines,self.job,e.SHORT)
        self.assertFalse(e.cut.english_report(seg,self.lines)['holds'])
        self.assertEqual(seg[-1]['end'],6005)
        for c,l in zip(self.cues,seg,strict=True):
            self.assertEqual(e.label(c,l).size,(1080,2160))
            pieces,size,width=e.cut.subtitle_lines(l['ko'],e.BREAKS.get(l['id']))
            self.assertEqual(' '.join(pieces),l['ko'])
            self.assertGreaterEqual(size,44)
            self.assertLessEqual(width,419)


    def test_key_positions(self):
        frames=e.samples(self.cues)
        self.assertEqual(frames,sorted(frames))
        self.assertEqual(len(set(i for i,n in frames)),47)
        for c in self.cues:
            if c.get('changes'):
                k=c['start']+c['changes']['frame']
                self.assertIn([c['id'],k],frames)
                self.assertIn([c['id'],k-1],frames)

    def test_titles(self):
        self.assertEqual(e.TITLE,('마인크래프트 낚시','찌가 물에 닿은 걸 어떻게 알까?'))
        self.assertEqual(set(e.QUESTIONS),set(c['shot'] for c in self.cues))
        self.assertEqual(set(e.QUESTIONS),set(l['shot'] for l in self.lines))

    def test_frame_ids(self):
        for c in self.cues:
            if c.get('sourcePts'):
                continue
            self.assertEqual(len(c['views']),c['count'])
            for n,(shot,idx,pose) in enumerate(c['views']):
                self.assertEqual((shot,idx),(c['shot'],n))
                self.assertTrue(0<=pose<1663)
