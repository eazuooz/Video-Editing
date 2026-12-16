import unittest,json,math
import score085 as g
from series import P,read
from itertools import combinations


def end(i):
    return g.pose(i,g.TICKS[i])


class ForestFrames(unittest.TestCase):
    def test_states_and_source(self):
        scenes={q['id']:int(q['shot'][1:]) for q in read(P/'drafts/085-pilot.json')['lines'] if q['shot'][0]=='D'}
        self.assertEqual(scenes,g.VIEWS)
        self.assertEqual(len(list(g.testposes())),400)
        self.assertEqual(len(g.VIEWS),80)
        self.assertEqual({end(i)['view'] for i in g.VIEWS},set(range(1,34)))
        for i,t in ((1,0),(2,-1),(86,100)):
            with self.assertRaises(ValueError):g.pose(i,t)

    def test_visible_points(self):
        total=0
        for i,n in g.TICKS.items():
            for t in range(n+1):
                s=g.pose(i,t)
                self.assertTrue(s['marks'] and s['ground'])
                for field,size in [('marks',3),('trees',6),('ground',4),('rings',7),('dots',5)]:
                    self.assertEqual(len(s[field])%size,0)
                    self.assertTrue(all(map(math.isfinite,s[field])))
                for pt in zip(*[iter(s['marks'])]*3,strict=True):
                    x,y=g.project(s,pt)
                    self.assertTrue(65<x<1015 and 130<y<925,(i,t,x,y))
                    total+=1
        self.assertEqual(total,6213)

    def test_same_land_and_count(self):
        left,right=end(4)['trees'][:354],end(4)['trees'][354:]
        self.assertEqual(len(left),len(right))
        for j in range(2,6):
            self.assertEqual(left[j::6],right[j::6])
        self.assertEqual(len(g.CONFLICTS),56)
        self.assertEqual(min((g.dist(a,b),i,j) for (i,a),(j,b) in combinations(enumerate(g.FREE),2))[1:],(24,58))
        self.assertGreater(min(g.dist((6.3,5.4),q) for q in g.FREE),1.22)
        self.assertEqual(end(74)['step'],56)
        self.assertEqual(end(75)['step'],56)

    def test_string_and_grid(self):
        self.assertLess(end(25)['nearest'],1)
        self.assertGreater(end(26)['nearest'],1)
        self.assertAlmostEqual(g.GAP*math.sqrt(2),1)
        self.assertAlmostEqual(end(53)['nearest'],1)
        self.assertLess(end(54)['nearest'],1)
        self.assertGreater(g.GAP*2,1)
        self.assertEqual(end(56)['checks'],6)
        self.assertEqual(end(60)['checks'],3)
        self.assertEqual(round(g.dist(g.ORIGIN,g.CLOSE),2),1.26)
        self.assertEqual(round(end(49)['nearest'],2),.49)
        self.assertEqual(round(end(61)['nearest'],2),1.22)
        self.assertEqual(end(61)['trees'][-6:-4],list(g.GOOD))

    def test_named_tree_not_deleted(self):
        self.assertIn(8,g.BOOK[26][1])
        self.assertNotIn(8,g.BOOK[27][1])
        self.assertEqual(end(65)['checks'],30)
        self.assertEqual(end(65)['trees'],end(67)['trees'])
        self.assertEqual(end(67)['active'],end(65)['active']-1)
        self.assertEqual([end(i)['active'] for i in (69,70,71,72)],[3,1,1,0])
        self.assertEqual(end(72)['trees'],end(69)['trees'])

    def test_starts(self):
        for i in [79,81,83]:
            self.assertEqual(len(end(i)['dots']),500)
            self.assertEqual(end(i)['ground'],[12,12,24,9])
        self.assertEqual(len(end(84)['dots']),1000)
        self.assertLess(end(81)['nearest'],.15)
        self.assertGreater(end(83)['nearest'],1)
        self.assertEqual(end(86)['trees'],end(75)['trees'])
