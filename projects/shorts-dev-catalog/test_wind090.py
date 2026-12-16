import math
import unittest
import wind090 as w


class Leaves(unittest.TestCase):
    def test_phase(self):
        self.assertEqual(w.bend(-3,.425,False),w.bend(2,.425,False))
        self.assertAlmostEqual(w.bend(-3,.425,True),w.bend(1,1.425,True))
        self.assertEqual(w.bend(1,.425,True),0)

    def test_same_distance(self):
        for leaf in (w.CLEAR,w.SHADE):
            self.assertAlmostEqual(math.dist(leaf,w.FAN),4.)
            self.assertEqual(w.fan_at(leaf,False),(1,0))
        self.assertEqual(w.fan_at(w.OUTSIDE,False),(0,0))
        self.assertEqual(w.fan_at((2,0),False),(1,0))

    def test_shadow(self):
        self.assertTrue(w.wind_shadow(w.SHADE))
        self.assertTrue(w.wind_shadow((3.,2.)))
        self.assertFalse(w.wind_shadow((3.,2.001)))
        self.assertFalse(w.wind_shadow(w.CLEAR))
        self.assertFalse(w.wind_shadow(w.NEAR))
        self.assertEqual(w.fan_at(w.CLEAR,True),(1,0))
        self.assertEqual(w.fan_at(w.SHADE,True),(0,0))

    def test_table(self):
        f=w.bake()
        self.assertEqual((len(f),len(f[0])),(33,41))
        self.assertIs(w.bake(),f)
        for pt in [(-5,-4),(5,4),(-2,1),(.25,.5),(-1,-1),(0,0)]:
            self.assertEqual(w.at(pt),w.design(*pt))
        self.assertEqual(w.at((5.1,0)),(0,0))
        with self.assertRaises(ValueError):w.at((math.nan,0))
        pts=[w.at((x,z))for x in (-1.5,-1.25)for z in (1,1.25)]
        for j,a in enumerate(w.at((-1.375,1.125))):
            self.assertAlmostEqual(a,sum(p[j]for p in pts)/4.)

    def test_crossing(self):
        a=w.path((-3,.55),240)
        b=w.path((-3,-.55),240)
        finer=w.path((-3,.55),480,120)
        self.assertEqual(len(a),241)
        self.assertGreater(a[-1][0],3.)
        self.assertLess(w.path((-3,0),240)[-1][0],-.25)
        for (x,z),(u,v),pt in zip(a,b,finer[::2],strict=True):
            self.assertAlmostEqual(x,u)
            self.assertAlmostEqual(z,-v)
            self.assertLess(math.dist((x,z),pt),.001)
            if abs(x)<=.25:self.assertGreater(z,1.95)
