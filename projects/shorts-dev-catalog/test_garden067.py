import unittest
from math import dist
from garden067 import *

class GardenTests(unittest.TestCase):
    def test_cursor_and_garden(self):
        for name in TRAILS:
            for angle in (36.,52.,77.):
                cam=Camera(-30.,angle)
                for x in [0.,1.,2.,3.,5.,6.,7.,8.]:
                    for z in [-1.,0.,1.]:
                        point=x,floor(name,x),z
                        self.assertLess(dist(cam.pick(name,cam.plane(point)),point),1.e-6)
                self.assertIsNone(cam.pick(name,(25,25)))
    def test_uppermost_surface(self):
        c=Camera(30.,36.)
        near=c.pick('step',c.plane((4.2,0.,0.)))
        self.assertAlmostEqual(near[0],4.)
        self.assertTrue(0<near[1]<2.)
        p=c.pick('step',c.plane((4.2,0.,1.25)))
        self.assertLess(p[0],4.)
        self.assertAlmostEqual(p[1],2.)
    def test_fixed_height(self):
        self.assertEqual(gap('ramp','level',3.5),0.)
        self.assertLess(gap('ramp','level',7.),0.)
        self.assertEqual(gap('descent','level',7.),2.75)
    def test_far_near(self):
        self.assertEqual(gap('ramp','cursor',8.,2.),-1.25)
        self.assertEqual(gap('ramp','cursor',8.,8.),.75)
        for x in range(9):
            self.assertEqual(fly('constant','cursor',x,2.),fly('constant','cursor',x,8.))
            self.assertEqual(fly('ramp','follow',x,2.),fly('ramp','follow',x,8.))
    def test_cliff(self):
        top,bottom=polyline('step','follow')
        self.assertEqual(top[-1],(4.,2.75,0.))
        self.assertEqual(bottom[0],(4.,.75,0.))
        self.assertEqual(len(polyline('step','level')),1)
    def test_skew(self):
        def shift(d):
            c=Camera(-30.,d)
            return dist(c.plane((2.,0.,0.)),c.plane((2.,.75,0.)))
        self.assertGreater(shift(36.),shift(77.))
        self.assertAlmostEqual(shift(90.),0.)
    def test_invalid(self):
        for x in [-1,9,float('nan')]:
            with self.assertRaises(ValueError):floor('ramp',x)
        with self.assertRaises(ValueError):fly('ramp','cursor',2.,0.)

if __name__=='__main__':
    unittest.main()
