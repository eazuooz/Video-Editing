import unittest
import timing097 as c


class Clock(unittest.TestCase):
    def test_one_second(self):
        self.assertEqual(c.stamp(23885),6114816-256)
        self.assertEqual(c.SCALE//c.STEP,60)
        for size in [1,2,60,180,1021,23886]:
            src=[c.stamp(i) for i in range(23886-size,23886)]
            self.assertEqual(c.ticks(size),size)
            self.assertEqual(c.expand(src),src)
            c.validate(src,src)

    def test_bad_intervals(self):
        for pts in [[],[256,256],[1],[256.0],[0,512],[23886*256]]:
            with self.assertRaises(ValueError):c.expand(pts)
        with self.assertRaises(ValueError):c.validate([0],[0,0])
