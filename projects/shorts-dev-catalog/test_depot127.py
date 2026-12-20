import unittest
import depot127 as m


class Neighbours(unittest.TestCase):
    def test_cross_boundary_and_circle(self):
        points=[(-1,-1),(0,0),(3,-1),(3,3),(4,0),(-1,4)]
        _,a=m.measure(points,False)
        _,b=m.measure(points,True)
        self.assertEqual(a,b)
        self.assertEqual(b[0],[1,2])
        self.assertIn(4,b[1])
        self.assertNotIn(3,b[1])

    def test_packed(self):
        for size in [0,1,4,71]:
            points=[(i*.01,0) for i in range(size)]
            self.assertEqual(m.measure(points,True),m.measure(points,False))

    def test_formation(self):
        p=m.report()
        self.assertEqual(p['allTests'],999000)
        self.assertEqual(p['candidates'],35)
        self.assertEqual(len(p['hits']),12)
        self.assertLess(p['accepted'],p['localTests'])
        self.assertLess(p['localTests'],p['allTests'])
        for period in [p['simultaneous'],p['staggered']]:
            self.assertEqual(sum(t['decisions'] for t in period),1000)
            self.assertEqual(sum(t['distances'] for t in period),p['localTests'])
        self.assertEqual([t['decisions'] for t in p['staggered']],[167]*4+[166]*2)
        self.assertEqual([t['decisions'] for t in p['simultaneous']],[1000]+[0]*5)
