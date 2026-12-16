import unittest
from frames081 import STEP,expand,validate,boundary


class RhythmClock(unittest.TestCase):
    def test_full_clock(self):
        pts=[round(STEP*j) for j in range(14065)]
        out=expand(pts)
        self.assertEqual(list(dict.fromkeys(out)),pts)
        self.assertEqual(len(out),14174)
        validate(pts,out)
    def test_windows_keep_phase(self):
        for n in (0,1,3200,13000):
            samples=[round(STEP*(n+j))for j in range(360)]
            self.assertEqual(len(expand(samples)),boundary(360))
            self.assertLessEqual(abs(len(expand(samples))/60-360*float(STEP)/1000),1/120)
    def test_invalid(self):
        for bad in ([],[1,2],[0,17,17],[0,34],[1.0],[-1],[236221],[68,85,102]):
            with self.assertRaises(ValueError):expand(bad)
        with self.assertRaises(ValueError):validate([0,17,34],[0,34,17])
