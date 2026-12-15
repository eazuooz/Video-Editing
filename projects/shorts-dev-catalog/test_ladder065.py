import unittest
from ladder065 import dist, foot, hand, two_bones


class LadderPose(unittest.TestCase):
    def test_change_one_thing(self):
        self.assertAlmostEqual(hand(1,.30,1,'none').end[1],1.70)
        self.assertAlmostEqual(1.78-hand(1,.34,1,'none').end[1],.08)
        self.assertAlmostEqual(1.70-hand(1,.30,.88,'none').end[1],.072)

    def test_bones_and_contacts(self):
        for scale in [1.,.88]:
            for gap in [.30,.34]:
                for j in range(121):
                    for p, lengths in [(hand(j/120,gap,scale),(.32,.30)),(foot(j/120,gap,scale),(.43,.41))]:
                        self.assertAlmostEqual(dist(p.root,p.hinge),scale*lengths[0])
                        self.assertAlmostEqual(dist(p.hinge,p.end),scale*lengths[1])
                        self.assertLess(p.miss,1e-8)
                        self.assertLess(p.hinge[0],0.)
                self.assertAlmostEqual(hand(1,gap,scale).end[1],1.10+2*gap)
                self.assertAlmostEqual(foot(1,gap,scale).end[1],.12+2*gap)

    def test_jump_on_contact(self):
        step=lambda strategy: dist(hand(59/60,strategy=strategy).end,hand(1,strategy=strategy).end)
        self.assertGreater(step('snap'),.08)
        self.assertLess(step('blend'),.001)

    def test_out_of_reach(self):
        self.assertGreater(hand(1,scale=.76).miss,.05)
        self.assertLess(hand(1,scale=.76,reach_up=.11).miss,1e-8)

    def test_bend_and_singular_cases(self):
        for s in (-1,1):
            self.assertGreater(two_bones((0,0),(1,0),1,1,s).hinge[1]*s,0)
            p=two_bones((0,0),(0,0),1,1,s)
            self.assertAlmostEqual(dist(p.hinge,p.end),1)
            self.assertAlmostEqual(two_bones((0,0),(0,0),2,1,s).miss,1.)
            self.assertRaises(ValueError,two_bones,(0,0),(0,0),-1,1,s)
