import unittest
import timing099 as c


class Clock(unittest.TestCase):
    def test_one_second(self):
        self.assertEqual(c.stamp(34502),34502*3003)
        pts=[c.stamp(j) for j in range(30,60)]
        self.assertEqual(c.expand(pts),[p for p in pts for _ in range(2)])
        for j in [1,12,72,84,96,120,250,251,501,1445]:
            src=[c.stamp(i) for i in range(j)]
            out=c.expand(src)
            self.assertEqual(sorted(set(out)),src)
            self.assertLessEqual(abs(len(out)*1500-3003*j),750)
            for i,p in enumerate(out):
                self.assertTrue(p<=i*1500+750<p+3003)
        self.assertEqual(c.ticks(250),500)
        self.assertEqual(c.ticks(251),503)

    def test_boundaries_of_shore_shot(self):
        i=(1080*90000+3002)//3003
        pts=[c.stamp(j) for j in range(i,i+96)]
        self.assertEqual(len(c.expand(pts)),192)
        self.assertEqual(pts[0]//90000,1080)
        self.assertEqual(c.stamp(c.TOTAL-1)+c.STEP,103612509)

    def test_bad_intervals(self):
        for pts in [[],[3003,3003],[1],[3003.0],[0,6006],[34503*3003]]:
            with self.assertRaises(ValueError):c.expand(pts)
        with self.assertRaises(ValueError):c.validate([0],[0])
