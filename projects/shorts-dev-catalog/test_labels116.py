"""CPU layout, mocked panel calls and geometric tests. No images or work files."""
from functools import lru_cache
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from fontTools.ttLib import TTFont
import labels116 as labels
from test_guide116_v2 import predicted


@lru_cache(None)
def dimensions(text, size):
    x, y, u, v = labels.guide.font(size).getbbox(text)
    return u-x, v-y


def pose(cue, t):
    return labels.model.packet(labels.SHOTS[cue], t)


def words(cue, t, reached=True, **kwargs):
    return ' '.join(labels.captions(pose(cue, t), cue=cue, reached=reached, **kwargs))


class Guide(unittest.TestCase):
    def test_all_anchor_phrases_and_cue_runs(self):
        draft = json.loads((Path(__file__).parent/'drafts/116-lesson-v3.json').read_bytes())
        anchors = [a for a in labels.prep116.anchors(draft) if 'focusTick' in a]
        self.assertEqual(set(labels.ANCHORS), set(range(1,52))-{1,25,51})
        for entry in anchors:
            i = entry['id']
            self.assertEqual(labels.ANCHORS[i], (entry['phrase'], entry['focusTick']))
            self.assertEqual(labels.SHOTS[i], entry['shot'])
            self.assertEqual(labels.RUNS[i], tuple(entry['modelRun']) if entry['modelRun'] else None)
        for cue, phrase in labels.VALUE_ANCHORS.items():
            self.assertEqual(draft['lines'][cue-1]['ko'].split().count(phrase), 1)
        self.assertEqual([i for i,r in labels.RUNS.items() if r is None], [10,11,17,18,23,24])

    def test_both_languages_cover_every_tick_before_and_after_speech(self):
        with TTFont(str(labels.guide.old.FONT), lazy=True) as f:
            glyphs = set(f.getBestCmap())
        seen = set()
        for cue, run in labels.RUNS.items():
            for tick in range(*run) if run else (labels.ANCHORS[cue][1],):
                row = pose(cue, tick)
                if run:
                    seen.add((labels.SHOTS[cue], tick))
                for lang in ('ko', 'en'):
                    states = [(False, None), (True, None)]
                    if cue in labels.VALUE_ANCHORS:
                        states.append((True, False))
                    for reached, value in states:
                        top, bottom = labels._text(row, lang, cue, reached, value)
                        for text, size, width in ((top,35,650),(bottom,36,864)):
                            self.assertTrue(text and all(ord(g) in glyphs for g in text), text)
                            w,h = dimensions(text, size)
                            self.assertLessEqual(w,width,text)
                            self.assertLessEqual(h,56,text)
        self.assertEqual(len(seen),1515)

    def test_staged_measurements(self):
        for i, tick, result in [(4,60,'밝을수록'),(7,60,'40 cm'),(8,75,'네 마디'),(9,120,'뿌리 0'),
                (18,0,'2 m'),(20,60,'시차'),(22,30,'시차'),(26,0,'72'),(27,30,'10개'),
                (29,90,'720'),(32,60,'정점 셰이더'),(33,90,'지금 0개'),(34,0,'64포기'),
                (35,30,'256'),(39,60,'1,280'),(44,31,'잔무늬'),(50,61,'오른쪽이 먼저')]:
            self.assertNotIn(result, words(i,tick,False))
            self.assertIn(result, words(i,tick))
        self.assertNotIn('뿌리 0', words(9,119))
        self.assertIn('1초',words(20,60))
        self.assertIn('0.5초',words(22,30))
        self.assertNotIn('256',words(35,30,value_reached=False))
        self.assertIn('256',words(35,30,value_reached=True))
        self.assertIn('1,024 + 256 = 1,280',words(39,60,lang='en'))
        self.assertRaises(ValueError, words,35,30,False,value_reached=True)
        self.assertRaises(ValueError, words,35,30,'yes')
        self.assertRaises(ValueError, words,35,30,lang='fr')

    def test_native_reuse_keeps_requested_speed_and_direction(self):
        shared = pose(20,60)
        def read(cue,t):
            return labels.captions(shared, 'en', cue=cue, reached=True, tick=t)
        self.assertIn('1 s apart',read(20,60)[1])
        self.assertIn('0.5 s apart',read(22,30)[1])
        self.assertIn('Reverse',read(49,60)[1])
        self.assertEqual(words(48,59),words(49,60))
        self.assertEqual(words(49,60),words(50,61,False))
        self.assertNotIn('peaked',read(49,60)[0])
        self.assertIn('Right peaked first',labels.captions(pose(19,59), 'en',
                      cue=50,reached=True,tick=61)[0])
        self.assertRaises(ValueError,read,22,31)
        self.assertRaises(ValueError,read,49,61)
        self.assertRaises(ValueError,read,48,60)
        self.assertRaises(ValueError,read,1,60)
        self.assertRaises(ValueError,read,False,0)
        self.assertRaises(ValueError,labels.requested,dict(shared,speed=-1.),20,60)
        self.assertRaises(ValueError,labels.requested,pose(40,0),42,25)
        self.assertEqual(labels.requested(pose(35,30),37,29),pose(37,29))

    def test_projected_envelope_exits_before_behind(self):
        for t in range(61):
            cue = 40 if t<14 else 41 if t<25 else 42 if t<52 else 43
            row = pose(cue,t)
            self.assertEqual(labels.edge_distance(row)>=0,t<25)
            self.assertEqual(bool(row['behind'][3]),t>=52)
            for group,active in enumerate(row['submit']):
                if active:
                    for i in range(group*64,(group+1)*64):
                        top = labels.model.centreline(row,i)[-1]
                        p = labels.score.project(row['top'],top)
                        if p and 0<=p[0]<1080:
                            self.assertGreater(p[1],168)
        self.assertAlmostEqual(labels.edge_distance(pose(41,24)),.026,places=3)
        self.assertAlmostEqual(labels.edge_distance(pose(42,25)),-.299,places=3)
        self.assertIn('일부',words(41,24))
        self.assertIn('1,152',words(42,25))
        self.assertNotIn('뒤',words(42,51))
        self.assertIn('뒤',words(43,52))

    def test_zoom_margin_and_flag_separation(self):
        for cue in (26,30):
            row = pose(cue,0)
            pts = [labels.score.project(row['bottom'],[x,0,z],1)
                   for x,z,_ in zip(*[iter(row['roots'])]*3,strict=True)]
            self.assertEqual(len(pts),72)
            self.assertLess(max(p[0] for p in pts)+15,896)
            self.assertTrue(all(540<=p[1]<1080 for p in pts))
        for t in range(121):
            row = pose(47,t)
            pole = labels.score.project(row['top'],row['poleXYZ'][-3:])
            tip = labels.score.project(row['top'],row['flagXYZ'][-3:])
            self.assertGreater(labels.hypot(pole[0]-tip[0],pole[1]-tip[1]),36)

    def test_mocked_panel_geometry_and_wrong_native_inputs(self):
        rgb, tile, pen = Mock(mode='RGB',size=(1080,1080)), Mock(), Mock()
        pen.textbbox.side_effect = lambda a,text,font: font.getbbox(text)
        with patch.object(labels.Image,'new',return_value=tile) as new, \
             patch.object(labels.ImageDraw,'Draw',return_value=pen):
            for cue, (_,tick) in labels.ANCHORS.items():
                row = pose(cue,tick)
                trace = dict(frame=4,shot=row['shot'],tick=tick,panels=[predicted(row,j) for j in (0,1)])
                for lang in ('ko','en'):
                    tile.reset_mock()
                    actual = labels.panel(rgb,row,trace,lang,frame=4,cue=cue,reached=True)
                    self.assertIs(actual,tile)
                    new.assert_called_with('RGB',(984,984),labels.INK)
                    self.assertEqual([item.args[1] for item in tile.paste.call_args_list],[(60,60),(60,552)])
            for bad in [dict(trace,frame=3), dict(trace,panels=[]), dict(trace,tick=119)]:
                self.assertRaises(ValueError,labels.panel,rgb,row,bad,frame=4,cue=cue,reached=True)


if __name__ == '__main__':
    unittest.main()
