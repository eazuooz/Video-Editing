from timing082 import STEP, TOTAL, expand, validate
import unittest


class CrossingTiming(unittest.TestCase):
    def test_selected_intervals(self):
        seen=set()
        for first in (12600,16770,17830,18165,23760,28275):
            pts=list(range(first*256,(first+180)*256,256))
            shown=expand(pts)
            validate(pts,shown)
            self.assertEqual(shown,pts)
            self.assertFalse(seen.intersection(pts))
            seen.update(pts)
        self.assertEqual(len(seen),1080)

    def test_bounds(self):
        last=STEP*(TOTAL-1)
        self.assertEqual(expand([last]),[last])
        for bad in ([],[0,512],[-256],[last+256],[256,0],[0,0],[False],[256.0],[1,257]):
            self.assertRaises(ValueError,expand,bad)

    def test_preserves_duration_and_order(self):
        pts=[0,256]
        for bad in ([0],[0,256,0,256],[0,0,256],[0,256,256],[256,0]):
            self.assertRaises(ValueError,validate,pts,bad)
        self.assertEqual(len(expand(list(range(0,TOTAL*STEP,STEP)))),56104)
