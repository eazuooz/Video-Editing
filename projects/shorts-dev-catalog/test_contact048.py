import unittest
from math import dist, sqrt
from contact048 import leg, chain, supported_height

class FootContact(unittest.TestCase):
    def test_pole_changes_knee_without_moving_endpoints(self):
        hip, tip = (0,.8,0), (0,0,0)
        front = leg(hip,tip,(1,0,0))
        side = leg(hip,tip,(0,0,1))
        for r in [front, side]:
            self.assertAlmostEqual(r.radius,sqrt(.45**2-.4**2))
            self.assertAlmostEqual(dist(r.knee,hip),.45)
            self.assertAlmostEqual(dist(r.knee,tip),.45)
            self.assertAlmostEqual(r.miss,0)
        self.assertGreater(front.knee[0],.2)
        self.assertGreater(side.knee[2],.2)
        self.assertEqual(front.ankle,side.ankle)

    def test_both_feet_reach_after_lowering_hips(self):
        hips = [(0,1.06,-.1),(0,1.06,.1)]
        targets = [(-.25,.08,-.1),(.25,.28,.1)]
        before = [leg(h,t,(1,0,0)).miss for h,t in zip(hips,targets)]
        self.assertGreater(before[0],.11)
        self.assertAlmostEqual(before[1],0)
        y=supported_height(hips,targets)
        self.assertAlmostEqual(y,.08+sqrt(.9**2-.25**2))
        for (x,_,z),foot in zip(hips,targets):
            self.assertAlmostEqual(leg((x,y,z),foot,(1,0,0)).miss,0)

    def test_outside_reach_never_stretches(self):
        for h,expected in [(1.2,.3),(.1,.2)]:
            r=leg((0,h,0),(0,0,0),(1,0,0),.6,.3)
            self.assertAlmostEqual(r.miss,expected)
            self.assertAlmostEqual(dist(r.knee,(0,h,0)),.6)
            self.assertAlmostEqual(dist(r.knee,r.ankle),.3)

    def test_undefined_bend_and_impossible_stance_are_reported(self):
        with self.assertRaises(ValueError):
            leg((0,.7,0),(0,0,0),(0,-1,0))
        with self.assertRaises(ValueError):
            supported_height([(0,1,0)]*2,[(1,0,0),(0,0,0)])
        with self.assertRaises(ValueError):
            supported_height([(0,1,0)]*2,[(0,0,0),(0,.96,0)])

    def test_multiple_links_keep_lengths_and_return_to_start(self):
        p=((0,0,0),(.3,0,0),(.6,0,0),(.9,0,0))
        goal=(.43,.67,0)
        rows=list(chain(p,goal))
        self.assertLessEqual(len(rows),25)
        self.assertGreater(len(rows),3)
        for tag,points in rows:
            if tag=='tip fixed':
                self.assertEqual(points[-1],goal)
            else:
                self.assertEqual(points[0],p[0])
            for a,b in zip(points,points[1:]):
                self.assertAlmostEqual(dist(a,b),.3)
        self.assertLessEqual(dist(rows[-1][1][-1],goal),.001)
        self.assertEqual(len(list(chain(p,goal,limit=1))),3)
        tag,last=list(chain(p,(0,1.5,0)))[-1]
        self.assertEqual(tag,'extended')
        self.assertAlmostEqual(dist(last[-1],(0,1.5,0)),.6)
