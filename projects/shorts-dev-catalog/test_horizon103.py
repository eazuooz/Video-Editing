from math import acos, exp, radians, pi, sqrt, atan, tan
import unittest
from horizon103 import Atmosphere


class ViewTest(unittest.TestCase):
    def setUp(self):
        self.sky = Atmosphere()

    def test_vertical(self):
        for h in (.1, 8., 24., 48., 69.):
            xy, total = self.sky.column(h,pi/2,1024)
            self.assertAlmostEqual(total,8*(exp(-h/8)-exp(-70/8)),delta=.00004)
            self.assertEqual(len(xy),1024)
            self.assertTrue(all(a[2]<b[2] for a,b in zip(xy,xy[1:])))

    def test_black_up_but_a_band_at_the_limb(self):
        for h in (71.,150.,400.):
            self.assertIsNone(self.sky.segment(h,0.))
            self.assertEqual(self.sky.column(h,pi/2),([],0.))
            cross = -self.sky.dip(h)+radians(.2)
            a,b,hit = self.sky.segment(h,cross)
            self.assertTrue(0 < a < b and not hit)
            self.assertGreater(self.sky.column(h,cross)[1],10.)

    def test_first_hit_blocks_the_back_half(self):
        a,b,hit = self.sky.segment(100.,-pi/2)
        self.assertTrue(hit)
        self.assertAlmostEqual(a,30.)
        self.assertAlmostEqual(b,100.)
        self.assertEqual(self.sky.segment(10.,-pi/2)[1],10.)

    def test_horizon_bends_and_every_column_is_tangent(self):
        half = tan(radians(54))
        for height in (1.,12.,40.):
            ys = []
            for i in range(-100,101):
                x=i/100
                y=self.sky.horizon(height,x,radians(108))
                angle=atan(y*half/2/sqrt(1+(half*x)**2))
                self.assertAlmostEqual(-angle,self.sky.dip(height),places=12)
                self.assertTrue(self.sky.segment(height,angle-1e-6)[2])
                self.assertFalse(self.sky.segment(height,angle+1e-6)[2])
                self.assertFalse(self.sky.segment(height,angle)[2])
                ys.append(y)
            self.assertLess(ys[0],ys[100])
            self.assertAlmostEqual(ys[-1],ys[0])
        self.assertIsNone(self.sky.horizon(400.,1.,radians(108)))

    def test_tangents_from_outside(self):
        for h in (70.,75.,150.,199.6):
            self.assertIsNone(self.sky.segment(h,radians(.1)))
            outer = -acos(670/(600+h))
            self.assertIsNone(self.sky.segment(h,outer))
            self.assertIsNotNone(self.sky.segment(h,outer-1e-6))
            self.assertFalse(self.sky.segment(h,-self.sky.dip(h))[2])

    def test_same_observer_two_directions(self):
        self.assertEqual(self.sky.column(75.,radians(15)), ([],0.))
        a,b,ground = self.sky.segment(75.,radians(-24))
        self.assertFalse(ground)
        self.assertAlmostEqual(a,12.53,delta=.01)
        self.assertAlmostEqual(b,536.56,delta=.01)
        h = [self.sky.column(alt,radians(15),512)[1] for alt in (2,24,48,75)]
        self.assertTrue(all(x>y for x,y in zip(h,h[1:])))

    def test_bottom_corner(self):
        self.assertEqual(self.sky.horizon(47.22929843052735,1.,radians(108)), -1.)
        with self.assertRaises(ValueError):
            self.sky.horizon(1.,0.,radians(108),float('inf'))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.sky.dip(-1)
        with self.assertRaises(ValueError):
            self.sky.column(1., 0., 0)
        with self.assertRaises(ValueError):
            self.sky.horizon(1., 0., pi)


if __name__ == '__main__':
    unittest.main()
