import unittest
from PIL import Image, ImageDraw
import grid098 as panel
from score098 import TICKS, pose, project, markers, DEMO, BODY
from math import dist, hypot


class RoomLayout(unittest.TestCase):
    def test_captions_and_markers(self):
        d=ImageDraw.Draw(Image.new('RGB',(902,902)))
        for i,last in TICKS.items():
            panel.say(d,451,29,panel.titles[i],panel.white,38,837)
            panel.say(d,451,479,panel.notes[i],panel.mint,37,837)
            for tick in range(last+1):
                s=pose(i,tick)
                for j in range(2):
                    for m in markers(s,j):
                        x,y=project([s['above'],s['below']][j],m,j)
                        self.assertTrue(93<x<987 and 93<y-j*540<447)
                def loc(m):
                    x,y=project(s['below'],m,1)
                    return x*panel.small+61,(y-540)*panel.small+509
                def pt(k):return loc(markers(s,1)['pqr'.index(k)])
                panel.diagram(d,s,pt,loc)

    def test_bars_show_configured_channel_gains(self):
        for i,notes in DEMO.items():
            for j,note in enumerate(notes):
                s=pose(i,BODY[i]+8+55*j)
                a,b=panel.channels(s)
                if note.mode=='door':
                    self.assertEqual((a,b),panel.path(panel.approach(note.u)).stereo())
                elif note.mode in ('direct','quiet','muffled'):
                    self.assertEqual(a,b)
                    self.assertAlmostEqual(hypot(a,b),1 if note.mode=='direct' else .46)
                else:
                    self.assertGreater(b,a)
                    self.assertAlmostEqual(hypot(a,b),1 if note.mode=='turn' else panel.path().level)

    def test_comparison_and_return(self):
        self.assertEqual(2,len(DEMO[69]))
        for i in (21,69):
            self.assertEqual([0,1],[pose(i,BODY[i]+j)['repeat'] for j in (8,63)])
        self.assertIn('2.62',panel.notes[31])
        self.assertIn('0.33',panel.notes[32])
        self.assertIn('84°',panel.notes[55])
        self.assertIn('5.38',panel.notes[52])
