from timing081 import STEP, TOTAL, expand, validate
import unittest


class LostTiming(unittest.TestCase):
    def test_selected_intervals(self):
        seen=set()
        for first in (10,1860,1150,2900,720,5020):
            pts=list(range(first*512,(first+180)*512,512))
            shown=expand(pts)
            validate(pts,shown)
            self.assertEqual(len(shown),360)
            self.assertEqual(shown[::2],pts)
            self.assertEqual(shown[1::2],pts)
            self.assertFalse(seen.intersection(pts))
            seen.update(pts)
        self.assertEqual(len(seen),1080)

    def test_bounds(self):
        self.assertEqual(expand([3253760]),[3253760,3253760])
        for bad in ([],[0,256],[-512],[3254272],[0,1024],[512,0],[0,0],[False],[512.0],[1,513]):
            self.assertRaises(ValueError,expand,bad)

    def test_preserves_duration_and_order(self):
        pts=[0,512]
        for bad in ([0,512],[0,512,0,512],[0,0,512],[0,512,512,512]):
            self.assertRaises(ValueError,validate,pts,bad)
        self.assertEqual(len(expand(list(range(0,TOTAL*STEP,STEP)))),12712)
