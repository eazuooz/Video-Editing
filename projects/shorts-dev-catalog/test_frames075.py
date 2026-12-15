from frames075 import *
import unittest

class SourceFrames(unittest.TestCase):
    def test_actual_windows(self):
        for first,count,frames in [(10518, 140, 280), (11488, 143, 286), (12187, 137, 274), (14523, 135, 270), (17753, 135, 270), (18424, 146, 292)]:
            pts=[(first+i)*1001 for i in range(count)]
            out=expand(pts)
            validate(pts,out)
            self.assertEqual(len(out),frames)
            self.assertEqual({i:out.count(i) for i in pts if out.count(i)!=2},{})

    def test_nearest_boundary(self):
        pts=[1001*j for j in range(251)]
        seq=expand(pts)
        self.assertEqual(len(seq),503)
        self.assertEqual(seq[-3:],[pts[-1]]*3)
        validate(pts,seq)
        shifted=seq[:-3]+[pts[-2]]+seq[-2:]
        self.assertRaises(ValueError,validate,pts,shifted)

    def test_missing_frame(self):
        self.assertRaises(ValueError,expand,[0,2002])
        self.assertRaises(ValueError,expand,[1001,1001])
    def test_early_hold(self):
        pts=[j*1001 for j in range(160)]
        output=expand(pts)
        output[2]=0
        self.assertRaises(ValueError,validate,pts,output)
        self.assertRaises(ValueError,validate,pts,output[1:])
    def test_wrong_window(self):
        self.assertRaises(ValueError,validate,[10,1011],[0,0,1001,1001])
