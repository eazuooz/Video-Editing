import unittest
from score063 import VIEWS,TICKS,GAME,pose,testposes
from bezier063 import point


def end(i):
    return pose(i,TICKS[i])


class SliderExample(unittest.TestCase):
    def test_every_cut(self):
        self.assertEqual(GAME,{1,2,9,10,30,31,46,47,56,57,78,79})
        self.assertEqual(set(VIEWS.values()),set(range(1,11)))
        rows=list(testposes())
        self.assertEqual(len(rows),len({(s['id'],s['tick'])for s in rows}))
        self.assertEqual({s['id']for s in rows if s['tick']==TICKS[s['id']]},set(VIEWS))
        for i,tick in [(46,1),(20,-1),(21,TICKS[21]+1)]:
            with self.assertRaises(ValueError):pose(i,tick)

    def test_midpoints(self):
        self.assertEqual(end(15)['x'],4)
        p=end(29)
        self.assertEqual(p['dots'],[2.,4.,6.,4.])
        self.assertEqual((p['x'],p['y'],p['separation']),(4.,4.,4.))
        q=end(36)
        self.assertEqual(q['dots'],[1.,2.,5.,6.])
        self.assertEqual((q['x'],q['y']),(2.,3.))

    def test_curve_not_corner(self):
        for tick in range(65):
            p=pose(41,tick)
            self.assertAlmostEqual(p['y'],p['height']/2)
            self.assertEqual(p['x'],4)
        self.assertEqual(end(45)['y'],0)
        for i in (37,38,53,54):
            for j in range(TICKS[i]+1):
                p=pose(i,j)
                controls=list(zip(p['controls'][::2],p['controls'][1::2]))
                self.assertEqual(point(controls,p['f']),(p['x'],p['y']))

    def test_cubic_ends(self):
        p=end(52)
        self.assertEqual((len(p['dots']),len(p['pair'])),(6,4))
        self.assertGreater(p['y'],4.)
        self.assertLess(pose(54,24)['y'],4.)
        a,b=end(58),end(59)
        self.assertEqual(a['controls'][:2],b['controls'][:2])
        self.assertEqual(a['controls'][4:],b['controls'][4:])
        self.assertGreater(a['heading'],b['heading'])

    def test_clock_is_separate(self):
        for i,expected in [(71,(0,0)),(72,(4,2.5)),(73,(4,2.5)),(74,(4,2.5)),(75,(12,13.5)),(76,(16,16)),(77,(16,16))]:
            p=end(i)
            self.assertEqual((p['linear'],p['curved']),expected)
        self.assertEqual(pose(75,32)['curved'],8.)

if __name__=='__main__':unittest.main()
