from frames078 import expand, validate
import unittest

class OneForOne(unittest.TestCase):
    def test_exact_windows(self):
        shown=set()
        for first,count,frames in [(744, 336, 336), (12960, 243, 243), (19205, 237, 237), (20434, 306, 306), (39614, 291, 291), (44055, 316, 316)]:
            pts=[(first+i)*256 for i in range(count)]
            out=expand(pts)
            validate(pts,out)
            self.assertEqual(len(out),frames)
            self.assertEqual(pts,out)
            self.assertFalse(shown.intersection(out))
            shown.update(out)
        self.assertEqual(len(shown),1729)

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
