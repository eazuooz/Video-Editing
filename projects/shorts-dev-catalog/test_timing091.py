import unittest
import timing091 as c


class Clock(unittest.TestCase):
    def test_one_second(self):
        self.assertEqual(c.stamp(18501),18501*1001)
        pts=[c.stamp(j) for j in range(30,60)]
        self.assertEqual(c.expand(pts),[p for p in pts for _ in range(2)])
        for j in [1,12,72,84,96,120,250,251,501,1445]:
            src=[c.stamp(i) for i in range(j)]
            out=c.expand(src)
            self.assertEqual(sorted(set(out)),src)
            self.assertLessEqual(abs(len(out)*500-1001*j),250)
            for i,p in enumerate(out):
                self.assertTrue(p<=i*500+250<p+1001)
        self.assertEqual(c.ticks(250),500)
        self.assertEqual(c.ticks(251),503)

    def test_bad_intervals(self):
        for pts in [[],[1001,1001],[1],[1001.0],[0,2002],[18502*1001]]:
            with self.assertRaises(ValueError):c.expand(pts)
        with self.assertRaises(ValueError):c.validate([0],[0])
