from frames072 import *
import unittest

class SourceFrames(unittest.TestCase):
    def test_actual_windows(self):
        for first,count,frames in [(4377,151,303),(408,150,301),(1141,152,305),(2691,143,287),(3091,167,335),(5228,141,283)]:
            pts=[(first+i)*1000 for i in range(count)]
            out=expand(pts)
            validate(pts,out)
            self.assertEqual(len(out),frames)
            self.assertEqual({i:out.count(i) for i in pts if out.count(i)!=2},{(first+118)*1000:3})
    def test_missing_frame(self):
        self.assertRaises(ValueError,expand,[0,2000])
        self.assertRaises(ValueError,expand,[1000,1000])
    def test_early_hold(self):
        pts=[j*1000 for j in range(160)]
        output=expand(pts)
        output[2]=0
        self.assertRaises(ValueError,validate,pts,output)
        self.assertRaises(ValueError,validate,pts,output[1:])
    def test_wrong_window(self):
        self.assertRaises(ValueError,validate,[10,1010],[0,0,1000,1000])
