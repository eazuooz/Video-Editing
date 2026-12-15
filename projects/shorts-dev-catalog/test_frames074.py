from frames074 import expand, validate
import unittest

class OneForOne(unittest.TestCase):
    def test_exact_windows(self):
        shown=set()
        for first,count,frames in [(16771, 306, 306), (9254, 326, 326), (25049, 288, 288), (29313, 277, 277), (9930, 293, 293), (44033, 293, 293)]:
            pts=[(first+i)*256 for i in range(count)]
            out=expand(pts)
            validate(pts,out)
            self.assertEqual(len(out),frames)
            self.assertEqual(pts,out)
            self.assertFalse(shown.intersection(out))
            shown.update(out)
        self.assertEqual(len(shown),1783)

    def test_bad_input(self):
        for pts in ([],[0,512],[0,0],[1,257],[-256,0],[512,256]):
            self.assertRaises(ValueError,expand,pts)

    def test_missing_or_held(self):
        pts=[0,256,512]
        for values in (pts[1:],pts+[512],[0,0,512],[256,512,768],pts[::-1]):
            self.assertRaises(ValueError,validate,pts,values)

    def test_independence(self):
        pts=[0,256]
        out=expand(pts)
        out[0]=256
        self.assertEqual(pts[0],0)
