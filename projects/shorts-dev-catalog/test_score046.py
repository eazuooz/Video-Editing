import unittest
from score046 import LIGHT, INK, pose, span, testposes as poses


class ReliefTests(unittest.TestCase):
    def test_pilot_covers_every_line(self):
        self.assertEqual({s['id'] for s in poses()},set(range(1,56))-{1,23,38,52})
        self.assertEqual(len(list(poses())),137)
        for i in range(2,56):
            if i in (23,38,52):
                continue
            for tick in range(span(i)[1]+1):
                s = pose(i,tick)
                if s['focus']:
                    board = s['boards'][s['focus']-1]
                    self.assertTrue(0<=s['mx']<board['w'] and 0<=s['my']<board['h'])
                for b in s['boards']:
                    self.assertEqual(len(b['colors']),b['w']*b['h'])

    def test_one_corner(self):
        for line,before,after in ((4,0x70cec4,INK),(54,INK,0x70cec4)):
            a,b = [pose(line,t)['boards'][0]['colors'] for t in (9,10)]
            self.assertEqual([(k,x,y)for k,(x,y)in enumerate(zip(a,b)) if x!=y],[(98,before,after)])
        for j,k in enumerate((2,98)):
            a,b = [pose(11,t)['boards'][j]['colors'] for t in (9,10)]
            self.assertEqual([i for i,(x,y) in enumerate(zip(a,b))if x!=y],[k])

    def test_breath_and_eye(self):
        for t in range(33):
            top,upper,bottom,lower=pose(36,t)['boards']
            self.assertEqual(bottom['y'],764)
            self.assertEqual(top['y'],pose(34,t)['boards'][0]['y'])
            self.assertEqual(lower['colors'][7],bottom['colors'][16*9+10])
        self.assertEqual(pose(34,16)['boards'][0]['y'],309-25)
        for t in range(21):
            upper,small=pose(30,t)['boards']
            self.assertEqual(upper['colors'][9:11],small['colors'][74:76])

    def test_contour_and_dither(self):
        a,b = [pose(41,t)['boards'][0]['colors'] for t in (8,9)]
        self.assertEqual([(x,y) for x,y in zip(a,b) if x!=y],[(INK,LIGHT)]*6)
        for t in range(33):
            blocks=pose(50,t)['boards'][:5]
            self.assertEqual([b['colors'].count(0xff942f) for b in blocks],[0,4,8,12,16])
