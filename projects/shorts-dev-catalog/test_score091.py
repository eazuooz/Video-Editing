import unittest
from score091 import *


class StepTiming(unittest.TestCase):
    def test_search(self):
        self.assertEqual(BEST, ('B',24))
        self.assertEqual([round(100*COST[(name,0)]) for name in 'ABC'], [75,44,14])
        self.assertEqual([pose(i,0)['clip'] for i in [58,60,62]], list('ABC'))
        self.assertEqual(pose(70,0)['cursor'],36)
        self.assertEqual(pose(82,0)['clip'],'C')

    def test_contact(self):
        for i in (86,87):
            for j in range(TICKS[i]+1):
                p=pose(i,j)
                self.assertAlmostEqual(dist(p['left'][:3],(-HALF_WIDTH,ANKLE,0.)),0)
        self.assertGreater(pose(3,TICKS[3]//2)['left'][1],ANKLE+.11)
        self.assertAlmostEqual(pose(3,TICKS[3]//2)['right'][1],ANKLE)

    def test_first_and_last(self):
        for k in [0,24,72,96]:
            before=stroll(k-1)
            after=stroll(k)
            for key in ('left','right','root'):
                self.assertLess(dist(getattr(before,key),getattr(after,key)),.023)
        for k in range(-1,98):
            body=stroll(k)
            self.assertAlmostEqual(min(body.left[1],body.right[1]),ANKLE)

    def test_camera(self):
        self.assertEqual(set(TICKS),set(range(1,88))-{1,16,21,42,64,83})
        for i in TICKS:
            for t in range(TICKS[i]+1):
                s=pose(i,t)
                for panel,view in enumerate(('above','below')):
                    for pt in markers(s,panel):
                        x,y=project(s[view],pt,panel)
                        self.assertTrue(45<x<1035 and 30<y-panel*540<510, (i,t,x,y))


if __name__=='__main__':
    unittest.main()
