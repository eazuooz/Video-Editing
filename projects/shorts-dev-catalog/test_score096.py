import unittest
from score096 import *


def end(id):
    return pose(id,TICKS[id])


class Motion(unittest.TestCase):
    def test_story(self):
        self.assertEqual(len(VIEWS),70)
        self.assertEqual(len(list(testposes())),350)
        for i,ticks in TICKS.items():
            for t in range(ticks+1):
                s=pose(i,t)
                for j,key in enumerate(('above','below')):
                    self.assertEqual(len(markers(s,j)),3)
                    for p in markers(s,j):
                        x,y=project(s[key],p,j)
                        self.assertGreater(min(x,1080-x,y-540*j,540+540*j-y),56)
    def test_frozen(self):
        self.assertEqual(end(2)['angle'],end(3)['angle'])
        self.assertGreater(end(3)['x'],end(2)['x'])
        self.assertEqual(end(6)['x'],end(6)['other'])
        self.assertAlmostEqual(end(25)['angle'],pi)
        self.assertAlmostEqual(end(27)['angle'],2*pi)
        self.assertAlmostEqual(end(27)['travel'],LOOP)
    def test_bend(self):
        self.assertEqual(spline(0),(-1.,0.))
        self.assertEqual(spline(5),(1.,0.))
        self.assertEqual(end(19)['heading'],0.)
        self.assertAlmostEqual(end(21)['heading'],spline(end(21)['x'])[1])
        s=end(33)
        self.assertAlmostEqual(s['backX'],rail_x(s['travel']-3.48))
        self.assertLess(s['backX'],s['x'])
        with self.assertRaises(ValueError):rail_x(-1.)
    def test_springs(self):
        self.assertGreater(floor(end(36)['x']+AX),end(36)['front'])
        self.assertGreater(end(41)['front'],end(41)['head'])
        self.assertGreater(end(54)['front'],end(54)['rear'])
        self.assertAlmostEqual(end(54)['rear'],0)
        self.assertGreater(abs(end(45)['tail']),abs(end(47)['tail']))
        self.assertEqual(end(45)['x'],end(47)['x'])
    def test_forces(self):
        self.assertGreater(end(57)['lift'],0)
        self.assertEqual(end(57)['travel'],0.)
        self.assertEqual(end(63)['x'],end(63)['other'])
        self.assertEqual(end(69)['travel'],4.)
        self.assertEqual(end(69)['x']-end(69)['other'],2.)
        self.assertEqual(end(76)['angle'],0.)
        self.assertGreater(end(76)['x'],end(75)['x'])
