"""Native windows and cue transitions. No gameplay decode or persistent images."""
from copy import deepcopy
from fractions import Fraction
from types import SimpleNamespace
import unittest

import grass116 as study
from series import read


class Grass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft=study.script.proposal()
        cls.log=read(study.Q/cls.draft['candidate'])

    def data(self,name):
        x=self.draft['gameCandidates'][name]
        return deepcopy(x),deepcopy(self.log['shots'][x['candidate']])

    def test_all_frames_and_edges(self):
        for name,length,head,tail in [('G1',62,1,2),('G2',68,27,28)]:
            window,shot=self.data(name)
            seq=study.rows(name,window,shot)
            self.assertEqual(len(seq),length+12)
            self.assertEqual([i['cue'] for i in seq[:6]+seq[-6:]],[None]*12)
            self.assertEqual({i['cue']for i in seq[6:-6]},{head,tail})
            self.assertEqual(seq[6]['pts'],window['pts'][0])
            self.assertEqual(seq[-6]['pts'],window['pts'][1])
            self.assertEqual(len({i['pts']for i in seq}),length+12)
            self.assertEqual(len({i['full']for i in seq}),length+12)
            for row in seq:
                self.assertEqual(self.log['clock']['packetPts'][row['original']],row['pts'])
            base=Fraction(1,30000)
            block=dict(before=[r['pts']for r in seq[:6]],pts=[r['pts']for r in seq[6:-6]],
                       after=[r['pts']for r in seq[-6:]])
            frames=[SimpleNamespace(pts=i['pts'],time_base=base) for i in seq]
            result=list(study.field.checked_frames(frames,block,base))
            self.assertEqual([k for k,_ in result],list(range(-6,length+6)))
            frames[14].pts+=1
            with self.assertRaises(ValueError):list(study.field.checked_frames(frames,block,base))

    def test_modified(self):
        window,shot=self.data('G2')
        for key,value in [('confirmed',True),('viewport',[418,0,1080,1080]),('clip','prior'),
                          ('cues',[28,29]),('guardedLocal',[75,154]),('count',67)]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                study.rows('G2',dict(window,**{key:value}),shot)
        shot['pts'][102]+=1
        with self.assertRaises(AssertionError):study.rows('G2',window,shot)

    def test_display(self):
        for l in self.draft['lines']:
            if l['shot'] in study.FOCUS:
                tile=study.layout.label(study.TITLE,study.FOCUS[l['shot']],l['ko'],
                                        pose='puzzled' if l['id']==2 else None)
                self.assertIsNone(tile.crop((0,396,1080,1380)).getbbox())
                self.assertIsNotNone(tile.crop((0,1920,1080,2160)).getbbox())
