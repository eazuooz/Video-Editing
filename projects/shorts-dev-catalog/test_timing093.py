from timing093 import TOTAL, stamp, ticks, expand, validate
from series import P,read
import unittest


class StageClock(unittest.TestCase):
    def test_all_frames_and_windows(self):
        pts = [stamp(i) for i in range(TOTAL)]
        self.assertEqual(pts[:5],[0,256,512,768,1024])
        self.assertEqual(pts[-1],1441280)
        self.assertEqual(ticks(len(pts)),TOTAL)
        self.assertEqual({b-a for a,b in zip(pts,pts[1:])},{256})
        validate(pts,pts)

    def test_wrong_phase_or_missing_tick(self):
        for bad in ([],[-1],[1],[0,256,513],[256,768],[(TOTAL-1)*256,TOTAL*256],[0.,256]):
            with self.assertRaises(ValueError):
                expand(bad)
        with self.assertRaises(ValueError):
            validate([0,256],[0,0,256])
