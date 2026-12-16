import unittest
import timing090 as c

class Clock(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(c.stamp(37633),9634048)
        self.assertEqual(c.ticks(180),180)
        for i in [-1,37634,0.,True]:
            with self.assertRaises(ValueError):c.stamp(i)

    def test_reject_bad_cadence(self):
        src=[256,512,768]
        c.validate(src,src)
        for bad in [[256,256],[256,768],[1,257],[],[256.,512]]:
            with self.assertRaises(ValueError):c.expand(bad)
        for out in [src[:-1],src[::-1],src+[768]]:
            with self.assertRaises(ValueError):c.validate(src,out)
