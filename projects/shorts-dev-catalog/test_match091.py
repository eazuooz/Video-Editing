import unittest
from match091 import *
from climb065 import lengths


class Matching(unittest.TestCase):
    def test_shortlist_and_full_cycle(self):
        self.assertEqual(len(INDEX),72)
        self.assertEqual(len(INDEX['A',0][0])+len(INDEX['A',0][1]),20)
        f=features('A',0)
        shortlist={k:v for k,v in INDEX.items() if k[1]==0}
        rows=rank(f,intent(90),shortlist)
        self.assertEqual([name for (name,t),*rest in rows],list('CBA'))
        self.assertEqual([round(cost*100) for k,p,q,cost in rows],[14,44,75])
        self.assertEqual(rows[1][2],0)
        self.assertEqual(rows[2][1],0)
        all_rows=rank(f,intent(90),INDEX)
        self.assertEqual(all_rows[0][0],('B',24))
        self.assertEqual(rank(f,intent(0),INDEX)[0][0],('A',0))
        self.assertAlmostEqual(all_rows[0][3],.10997,places=5)

    def test_contact_and_ankle(self):
        a=sample('A',0)
        self.assertAlmostEqual(sample('B',0).left[1]-a.left[1],.12)
        for frame in range(13):
            self.assertLess(dist(transition('B',frame,start=24).left,a.left),1e-8)
        p=align('B',24,0)
        self.assertAlmostEqual(dist(p.right[:3],a.right[:3]),.0888,places=4)
        self.assertEqual(transition('B',0,start=24),a)
        self.assertEqual(transition('B',12,start=24),align('B',24,12))
        self.assertEqual(transition('B',0,0,24),p)
        self.assertEqual(transition('B',-1,start=24),sample('A',-1))
        with self.assertRaises(ValueError):transition('B',1,12,23)

    def test_rig_reach(self):
        for k,t in INDEX:
            for u in range(0,61):
                pose=align(k,t,u)
                for foot,side,x in [(pose.left,'L',-.099),(pose.right,'R',.099)]:
                    self.assertGreaterEqual(foot[1],ANKLE)
                    self.assertLess(dist((x,0,0),offset(foot,pose.root)),sum(lengths(side)[2:4]))

    def test_selection_margin(self):
        costs={key:d for key,p,t,d in rank(features('A',0),intent(90),INDEX)}
        self.assertEqual(choose(costs,('A',0)),('B',24))
        self.assertEqual(choose(costs,('C',0)),('C',0))
        self.assertEqual(choose(costs,('C',0),0),('B',24))
        with self.assertRaises(ValueError):choose(costs,('C',0),-1)
