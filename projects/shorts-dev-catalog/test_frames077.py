from frames077 import expand, validate
import unittest

class OneForOne(unittest.TestCase):
    def test_exact_windows(self):
        shown=set()
        for first,count,frames in [(5990, 310, 310), (2860, 260, 260), (3125, 280, 280), (6300, 257, 257), (6970, 304, 304), (10145, 292, 292)]:
            pts=[(first+i)*256 for i in range(count)]
            out=expand(pts)
            validate(pts,out)
            self.assertEqual(len(out),frames)
            self.assertEqual(pts,out)
            self.assertFalse(shown.intersection(out))
            shown.update(out)
        self.assertEqual(len(shown),1703)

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
