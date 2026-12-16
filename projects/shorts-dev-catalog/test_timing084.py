from timing084 import TOTAL, stamp, ticks, expand, validate
import unittest


class BraidClock(unittest.TestCase):
    def test_all_frames_and_rounding(self):
        pts = [stamp(i) for i in range(TOTAL)]
        self.assertEqual(pts[:5],[0,17,33,50,67])
        self.assertEqual(pts[-1],747500)
        self.assertEqual(ticks(len(pts)),TOTAL)
        self.assertEqual({b-a for a,b in zip(pts,pts[1:])},{16,17})
        self.assertTrue(all(abs(3*p-50*i)<=1 for i,p in enumerate(pts)))
        validate(pts,pts)
        for i in range(3):
            cut=pts[i:i+144]
            self.assertEqual(expand(cut),cut)

    def test_wrong_phase_or_missing_tick(self):
        for bad in ([],[-1],[1],[0,17,34],[17,50],[747500,747517],[50.,67]):
            with self.assertRaises(ValueError):
                expand(bad)
        with self.assertRaises(ValueError):
            validate([0,17],[0,0,17])
