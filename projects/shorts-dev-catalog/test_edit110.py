"""Verify both the recorded inputs and their small-screen labels without launching a renderer."""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from PIL import Image,ImageChops

import edit110 as e
from series import P,read


class AtticEdit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=e.film.flight.reviewed()
        cls.cues=cls.job['cues']
        cls.poses=e.film.flight.poses()
        cls.record=e.capture_check(cls.job,e.film.raw110.verify())
        cls.lab=SimpleNamespace(poses=cls.poses,engine=cls.record,gameIndex={})

    def test_frames(self):
        inspected=set(map(tuple,e.samples(self.cues)))
        games=set()
        native=set()
        for c in self.cues:
            for j in range(c['count']):
                shown=(c['id'],c['start']+j) in inspected
                if 'sourcePts' in c:
                    self.assertTrue(shown)
                    games.add(c['sourcePts'][j])
                else:
                    ix=e.index_at(c,j,self.poses)
                    if shown:
                        native.add(ix)
        self.assertEqual(len(games),564)
        self.assertEqual(native,set(range(1074)))
        self.assertEqual(len(inspected),1928)

    def test_earliest_64_row_exposure(self):
        c=self.cues[51]
        for i,rows in [(51,8),(52,64)]:
            pose=self.poses[e.index_at(c,i,self.poses)]
            self.assertEqual(pose['rows'],rows)
        invalid=deepcopy(c)
        invalid['views'][51][2]=c['views'][52][2]
        with self.assertRaises(ValueError):
            e.index_at(invalid,51,self.poses)

    def test_labels_and_subtitles(self):
        p=read(P/'plans/110.json')
        subs=e.cut.segments(p['lines'],self.job,e.SHORT)
        self.assertFalse(e.cut.english_report(subs,p['lines'])['holds'])
        self.assertEqual(p['title'].split(' #')[0],' '.join(e.TITLE))
        for c,sub in zip(self.cues,subs,strict=True):
            self.assertEqual(e.label(c,sub).size,(1080,2160))
            hint=e.BREAKS.get(c['id'])
            if hint:
                self.assertEqual(e.cut.subtitle_lines(sub['ko'],hint)[0][0],hint)

    def test_preserve_experiment(self):
        for line,offset in [(4,0),(13,0),(18,10),(35,1),(37,135),(51,2),(52,51),(52,52),(56,112)]:
            c=self.cues[line-1]
            ix=e.index_at(c,offset,self.poses)
            pic=e.material(self.lab,c,c['start']+offset)
            with Image.open(e.film.frame_path(self.record,ix)) as src:
                ref=src.convert('RGB').resize((984,984),Image.Resampling.LANCZOS)
            box=ImageChops.difference(pic,ref).getbbox()
            self.assertIsNotNone(box)
            self.assertLessEqual(box[3],73)
