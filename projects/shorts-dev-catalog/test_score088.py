import unittest
from math import dist, degrees
from score088 import pose, testposes, TICKS, VIEWS, project, controller, walk


class HingedDoor(unittest.TestCase):
    def test_passage(self):
        self.assertEqual(len(list(testposes())),380)
        self.assertEqual(sorted(set(VIEWS.values())),list(range(1,45)))
        for i,last in TICKS.items():
            for k in range(last+1):
                s=pose(i,k)
                for j,p in enumerate([s['actor'],s['second']]):
                    cam=s[['above','below'][j]]
                    x,y=project(cam,p['grip'],j)
                    if (s['main'],s['close'])[j]!='foot':
                        self.assertTrue(40<x<1040 and 15<y-j*540<525,(i,k,x,y))
                    if p['mode'] not in ('wrong','close'):
                        self.assertGreaterEqual(p['free'],-1e-6,(i,k))
                    if p['weight']==1 and p['mode'] in ('moving','fixed','slow','stop'):
                        self.assertAlmostEqual(p['error'],0,places=6)

    def test_blocking_control(self):
        self.assertEqual(controller(19,76),(0,0))
        self.assertEqual(controller(20,98),(-1,0))
        self.assertEqual(controller(21,180),(-1,-1))
        self.assertEqual(controller(22,78),(0,0))

    def test_compare_same_instant(self):
        s=pose(53,TICKS[53])
        a,b=s['actor'],s['second']
        self.assertEqual(a['angle'],b['angle'])
        self.assertGreater(b['reach'],a['reach'])
        s=pose(77,TICKS[77])
        self.assertGreater(degrees(s['actor']['angle']-s['second']['angle']),15)

    def test_intersections(self):
        for i in (12,60):
            self.assertLess(pose(i,TICKS[i])['actor']['free'],-.1)
        self.assertLess(min(pose(64,t)['opposite'] for t in range(TICKS[64]+1)),0)
        self.assertAlmostEqual(pose(9,0)['actor']['error'],.11,places=2)
        self.assertGreater(pose(20,TICKS[20])['actor']['reach'],walk.REACH)
        self.assertGreater(pose(70,TICKS[70])['actor']['impulse'],0)
        self.assertGreater(pose(73,0)['actor']['free'],0)
