import unittest
import timing098 as c


class Clock(unittest.TestCase):
    def test_one_second(self):
        self.assertEqual(c.stamp(28447),28447*512)
        pts=[c.stamp(j) for j in range(30,60)]
        self.assertEqual(c.expand(pts),[p for p in pts for _ in range(2)])
        for j in [1,12,72,84,96,120,250,251,501,1445]:
            src=[c.stamp(i) for i in range(j)]
            out=c.expand(src)
            self.assertEqual(sorted(set(out)),src)
            self.assertEqual(len(out),2*j)
            self.assertEqual(out[::2],src)
            self.assertEqual(out[1::2],src)
        self.assertEqual(c.ticks(251),502)

    def test_bad_intervals(self):
        for pts in [[],[512,512],[1],[512.0],[0,1024],[28448*512]]:
            with self.assertRaises(ValueError):c.expand(pts)
        with self.assertRaises(ValueError):c.validate([0],[0])
