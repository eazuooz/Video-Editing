import unittest
from PIL import Image, ImageDraw
import grid097 as panel
from score097 import TICKS, pose, project
from math import dist
from itertools import permutations


class LayoutChecks(unittest.TestCase):
    def test_all_captions_and_actual_markers_fit(self):
        pen=ImageDraw.Draw(Image.new('RGB',(902,902)))
        for i,last in TICKS.items():
            panel.say(pen,451,29,panel.titles[i],panel.white,38,837)
            panel.say(pen,451,479,panel.notes[i],panel.mint,37,837)
            for tick in range(last+1):
                s=pose(i,tick)
                for actor in s['people']:
                    x,y=project(s['above'],(actor['x'],1.86,actor['y']),0)
                    self.assertTrue(13<x*panel.small<767)
                    self.assertTrue(18<y*panel.small<374)

    def test_assignment_values(self):
        def cost(to):
            return sum(dist(start,panel.FINISH[t]) for start,t in zip(panel.STARTS,to))
        min_dist,slots=min((cost(p),p)for p in permutations(range(3)))
        self.assertEqual(list(slots),panel.COSTS['minimum']['seats'])
        self.assertEqual('14.28',f'{min_dist:.2f}')
        self.assertEqual('15.24',f'{cost((0,1,2)):.2f}')
        self.assertIn('14.28',panel.notes[70])
        self.assertIn('15.24',panel.notes[64])

    def test_crossing_on_both_routes(self):
        for start,end in [(panel.STARTS[1],panel.FINISH[2]),(panel.STARTS[2],panel.FINISH[1])]:
            point=(3,1.5)
            self.assertAlmostEqual(dist(start,end),dist(start,point)+dist(point,end))

    def test_fill_wait_and_release(self):
        def seat(id,t):return pose(id,t)['slots'][0]
        self.assertEqual([0,1,2,0,2],[seat(i,TICKS[i])['status'] for i in [16,17,19,26,27]])
        self.assertEqual(6,seat(27,TICKS[27])['guest'])
        self.assertEqual(0,seat(19,TICKS[19])['guest'])
