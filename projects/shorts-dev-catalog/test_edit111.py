import unittest
from PIL import Image
import edit111 as e
from series import read,P,W
import json


class Edit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=read(e.ROOT/read(e.GATE)['timingPath'])
        cls.cues=cls.job['cues']
        cls.lines=read(P/'plans/111.json')['lines']
        cls.poses=[json.loads(z) for z in (W/cls.job['score']).read_bytes().splitlines()]
        cls.rows=read(e.CAPTURE)['native']

    def test_text(self):
        seg=e.cut.segments(self.lines,self.job,e.SHORT)
        self.assertFalse(e.cut.english_report(seg,self.lines)['holds'])
        self.assertEqual(seg[-1]['end'],5420)
        for c,l in zip(self.cues,seg,strict=True):
            self.assertEqual(e.label(c,l).size,(1080,2160))
            pieces,size,width=e.cut.subtitle_lines(l['ko'],e.BREAKS.get(l['id']))
            self.assertEqual(' '.join(pieces),l['ko'])
            self.assertGreaterEqual(size,44)
            self.assertLessEqual(width,419)

    def test_word_edges(self):
        moves=e.marks()
        self.assertEqual(moves['16'],[[0,'shoulder'],[27,'elbow'],[72,'wrist']])
        for k,rows in moves.items():
            for frame,kind in rows:
                self.assertEqual(e.guide.current(moves,int(k),frame),(kind,0))
                self.assertNotEqual(e.guide.current(moves,int(k),frame-1)[0],kind)
        for i in (6,13,29):
            self.assertEqual(self.cues[i-1]['changes']['frame'],moves[str(i)][0][0])

    def test_coverage(self):
        samples=e.samples(self.cues)
        self.assertEqual(samples,sorted(samples))
        self.assertEqual(len(samples),258)
        self.assertEqual(set(c['id']for c in self.cues),set(i for i,j in samples))
        for c in self.cues:
            for j,_ in e.marks().get(str(c['id']),[]):
                self.assertIn([c['id'],c['start']+j],samples)

    def test_game(self):
        for shot,(key,a,b) in e.rush.WINDOWS.items():
            for i in range(a,b):
                kind='bellows' if shot=='G2' else 'hand'
                out=e.guide.game(Image.new('RGB',(984,984)),dict(shot=shot,sourceIndex=i),(kind,0))
                self.assertIsNotNone(out.getbbox())
            for outside in (a-1,b):
                with self.assertRaises(ValueError):
                    e.guide.track(shot,outside)

    def test_gap_is_clear(self):
        c=self.cues[37]
        base=Image.new('RGB',(984,984))
        rec=self.rows[c['views'][0][-1]]
        self.assertGreater(rec['detail']['wristGap'],5.68)
        out=e.guide.engine(base,self.poses[rec['frame']],rec,('gapSize',3))
        self.assertLess(out.getbbox()[3],200)

    def test_native_marks(self):
        base=Image.new('RGB',(984,984))
        for c in self.cues:
            if c['shot'][0]=='G': continue
            for edge,kind in e.marks().get(str(c['id']),[]):
                for j in (edge, min(edge+10,c['count']-1),c['count']-1):
                    index=c['views'][j][-1]
                    out=e.guide.engine(base.copy(),self.poses[index],self.rows[index],(kind,j-edge))
                    self.assertIsNotNone(out.getbbox())
