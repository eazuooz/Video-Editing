import unittest
from math import hypot, dist
from portal098 import path, approach, Opening, wavefront, hit_x, KEYS, EAR


class AcousticPathTests(unittest.TestCase):
    def test_bend_distance_and_apparent_direction(self):
        a=path()
        self.assertEqual(a.points,(KEYS,(1.8,0),EAR))
        self.assertAlmostEqual(a.metres,2*hypot(2,1.8))
        self.assertEqual(hit_x(KEYS,EAR),0)
        self.assertAlmostEqual(a.bearing,41.9872,places=4)
        self.assertAlmostEqual(a.bend,a.bearing*2)
        self.assertAlmostEqual(a.level,4/a.metres)
        self.assertTrue(820<a.cutoff<1100)

    def test_clear_and_same_side(self):
        a=path(opening=Opening(-1.,1.))
        self.assertEqual((a.level,a.bend,a.metres,a.cutoff),(1.,0.,4.,16000.))
        self.assertAlmostEqual(*a.stereo())
        self.assertEqual(path((1.,1.)).points,(KEYS,(1.,1.)))
        self.assertEqual(path((1.8,0.)).points,(KEYS,(1.8,0.)))

    def test_symmetric_and_rotated(self):
        r=path()
        l=path(opening=Opening(-3.,-1.8))
        self.assertAlmostEqual(l.metres,r.metres)
        self.assertAlmostEqual(l.pan,-r.pan)
        self.assertAlmostEqual(l.stereo()[0],r.stereo()[1])
        for angle in range(-180,181,10):
            a=path(yaw=angle)
            self.assertAlmostEqual(sum(g*g for g in a.stereo()),r.level*r.level)
        self.assertAlmostEqual(path(yaw=r.bearing).pan,0)

    def test_reached_doorway(self):
        values=[path(approach(i/1000))for i in range(1001)]
        self.assertTrue(all(a.metres>=b.metres-1e-9 and a.bend>=b.bend-1e-9
                            for a,b in zip(values,values[1:])))
        self.assertTrue(all(v.metres>=dist(v.points[-1],KEYS)-1e-8 for v in values))
        self.assertAlmostEqual(path(approach(1.8/4.2)).pan,0)
        self.assertEqual(len(values[-1].points),2)
        self.assertEqual(values[-1].cutoff,16000)
        self.assertTrue(all(abs(a.pan-b.pan)<.01 for a,b in zip(values,values[1:])))

    def test_limits(self):
        for pt in ((0,0),(float('inf'),2),KEYS):
            with self.assertRaises(ValueError):path(pt)
        with self.assertRaises(ValueError):Opening(1.,1.)
        with self.assertRaises(ValueError):approach(-.1)
        with self.assertRaises(ValueError):wavefront(0)

    def test_wave_comparison(self):
        low,p=wavefront(130.81)
        high,q=wavefront(1046.5)
        self.assertTrue(low>1.2>high)
        self.assertEqual(p[90],q[90])
        self.assertGreater(p[135],q[135])
        self.assertEqual(len(q),181)
