import unittest
from math import hypot
from surface064 import diffuse, geometry, gridpoint, normal, height


class Surface(unittest.TestCase):
    def test_height_and_slope(self):
        h=.00001
        for t in (.025,.15,.6,1.1):
            for x,z in ((.02,.04),(-.36,.12),(.52,-.54),(-.87,-.85)):
                dx=(height(x+h,z,t)-height(x-h,z,t))/(2*h)
                dz=(height(x,z+h,t)-height(x,z-h,t))/(2*h)
                expected=(-dx,1,-dz)
                n=normal(x,z,t)
                for a,b in zip(n,expected):
                    self.assertAlmostEqual(a,b/hypot(*expected),places=6)
                self.assertAlmostEqual(hypot(*n),1)

    def test_turn_light_without_moving_water(self):
        self.assertEqual(normal(0,0,1),(0,1,0))
        self.assertEqual(normal(.6,0,0),(0,1,0))
        x=.6
        left=diffuse(x,0,.5,(-1,.6,0))
        right=diffuse(x,0,.5,(1,.6,0))
        self.assertGreater(left-right,.7)
        self.assertEqual(left,diffuse(-x,0,.5,(1,.6,0)))
        self.assertEqual(height(x,0,.5),height(-x,0,.5))
        with self.assertRaises(ValueError):diffuse(0,0,1,(0,0,0))

    def test_triangles_face_up(self):
        steps=12
        tris=list(geometry(steps))
        self.assertEqual(len(tris),2*steps**2)
        self.assertEqual(set(v for tri in tris for v in tri),set(range((steps+1)**2)))
        area=0
        for tri in tris:
            a,b,c=[gridpoint(v%(steps+1),v//(steps+1),steps,1.5,.5) for v in tri]
            twice=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])
            self.assertGreater(twice,0)
            area+=twice/2
        self.assertAlmostEqual(area,9)

    def test_less_than_one_pixel_step_error_in_the_zoom(self):
        # Four metres span 900 pixels in the shaded view.
        steps=224
        worst=0
        for tick in (3,6,24,36,60):
            for i in range(steps):
                a=gridpoint(i,steps//2,steps,2,tick/60)
                b=gridpoint(i+1,steps//2,steps,2,tick/60)
                error=abs(height((a[0]+b[0])*.5,0,tick/60)-(a[1]+b[1])*.5)
                worst=max(worst,error)
        self.assertLess(worst*225,1)
