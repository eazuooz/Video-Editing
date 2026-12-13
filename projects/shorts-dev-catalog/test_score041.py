"""Motion contract sampled from every row used for the six engine demonstrations."""
import unittest
from score041 import pose,span,durations,testposes

def end(i):
    return pose(i,span(i)[1])

class Motion(unittest.TestCase):
    def test_reachable(self):
        all_rows=[pose(i,t) for i,n in durations.items() for t in range(n+1)]
        for r in testposes():self.assertIn(r,all_rows)
        for r in all_rows:
            for k in (0,1):
                x,y=r[f'x{k}'],r[f'y{k}']
                self.assertIn(r[f'phase{k}'],range(60))
                if r['demo'] in (1,2):
                    self.assertGreaterEqual(y,-16500)
                    if y>0:self.assertLessEqual(x+15000,20000)
                    if k and r['barrier']:self.assertGreaterEqual(x-15000,0)
                if r['demo']==3:
                    if x+15000>30000:self.assertGreaterEqual(y,10000)
                    if not k and r['barrier']:self.assertLessEqual(y,0)
                if r['demo']==5:self.assertGreaterEqual(y,r['deck'])

    def test_corner_and_recap(self):
        for i in (10,37,39):
            mid=pose(i,span(i)[1]//2)
            self.assertEqual((mid['x1'],mid['y1']),(5000,0))
            self.assertEqual((end(i)['x1'],end(i)['y1']),(5000,10000))
        self.assertEqual((end(14)['extend'],end(14)['barrier']),(10000,10000))

    def test_alternatives(self):
        self.assertEqual(end(23)['y1'],10000)
        self.assertEqual(end(23)['x0'],15000)
        self.assertEqual(end(29)['y0'],-16500)
        self.assertGreater(end(29)['y1'],0)
        for i in (36,38):
            row=end(i)
            self.assertEqual((row['clock0'],row['clock1']),(3,2))
            self.assertEqual(row['y1']-row['y0'],9900)
