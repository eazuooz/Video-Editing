import unittest
import edit112 as e
from series import P,read
from PIL import Image


class Edit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=read(e.ROOT/read(e.GATE)['timingPath'])
        cls.cues=cls.job['cues']
        cls.lines=read(P/'plans/112.json')['lines']

    def test_reading(self):
        seg=e.cut.segments(self.lines,self.job,e.SHORT)
        self.assertFalse(e.cut.english_report(seg,self.lines)['holds'])
        self.assertEqual(seg[-1]['end'],6340)
        for c,l in zip(self.cues,seg,strict=True):
            self.assertEqual(e.label(c,l).size,(1080,2160))

    def test_neighbor_sequence(self):
        seq=e.marks()['8']
        self.assertEqual([s for j,s in seq],['B','BA','BAC'])
        self.assertEqual(e.focus.current(seq,seq[1][0]-1)[0],'B')
        self.assertEqual(e.focus.current(seq,seq[1][0]),('BA',0))

    def test_coverage(self):
        samples=e.samples(self.cues)
        self.assertEqual(samples,sorted(samples))
        self.assertTrue([29,3077] in samples and [30,3078] in samples)
        self.assertEqual(set(c['id']for c in self.cues),set(i for i,j in samples))
        for c in self.cues:
            if c.get('changes'):
                self.assertIn([c['id'],c['start']+c['changes']['frame']],samples)

    def test_overlay_bounds(self):
        still=Image.new('RGB',(984,984))
        for j in [96,117,118]:
            out=e.focus.game(still.copy(),dict(window='G1',sourceIndex=j,phase=0))
            self.assertEqual(bool(out.getbbox()),j!=118)
        rows=e.f.capture_inputs()[-1]
        for i in e.focus.WORDS:
            c=self.cues[i-1]
            for j,kind in e.marks()[str(i)]:
                pose=rows[c['views'][j][-1]]
                if 'closing' in pose:
                    pose=e.close.RESTORED
                pair=[dict(e.close.checks.anchors(pose,p),kind=e.close.checks.display(pose,p)[0],
                           **e.close.checks.expected(pose)) for p in range(2)]
                out=e.focus.engine(still.copy(),c,j,pair,e.marks())
                self.assertIsNotNone(out.getbbox())
