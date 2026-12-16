import unittest
from score095 import *

class Score(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(len(VIEWS),64)
        for i,last in TICKS.items():
            for tick in range(last+1):
                s=pose(i,tick)
                self.assertIn(len(s['east']),(16,64))
                self.assertIn(len(s['west']),(16,64))
                for k,c in enumerate((s['above'],s['below'])):
                    for p in markers(s,k):
                        x,y=project(c,p,k)
                        self.assertGreater(min(x,1080-x,y-540*k,540*k+540-y),50)
    def test_marked_pixel(self):
        self.assertEqual([drawing(v,1)['east'][27] for v in range(12,15)],[1,2,3])
        self.assertEqual([drawing(27,t)['west'][15] for t in (0,.5,1)],[1,2,3])
        self.assertTrue(all(not any(drawing(27,t)['east'])for t in (0,.5,1)))
        self.assertEqual(drawing(30,1)['east'][27],3)
        self.assertEqual(drawing(41,1)['east'][27],2)
        self.assertEqual(drawing(6,1)['east'][27],3)
    def test_writes(self):
        self.assertEqual(drawing(23,1)['hit'],[0,1,3])
        self.assertEqual(drawing(31,.5)['west'],[0]*16)
        self.assertEqual(drawing(32,1)['east'],drawing(35,1)['east'])
        self.assertEqual(drawing(36,1)['east'],drawing(40,1)['east'])
        self.assertEqual([drawing(v,1)['count'] for v in (34,35,36,38,39,40,44)],[96,96,64,64,128,128,1])
        self.assertEqual(drawing(44,1)['east'][27],3)
