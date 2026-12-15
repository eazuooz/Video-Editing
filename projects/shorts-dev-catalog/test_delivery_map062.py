import math
import unittest
from delivery_map062 import affine, row, screen, NEAR, FAR, HORIZON


class DeliveryMapTests(unittest.TestCase):
    def test_stamps(self):
        self.assertEqual(affine(1,1,offset=(.5,.5)),(1.5,1.5))
        self.assertEqual(affine(1,1,scale=(1.5,2)),(1.5,2))
        self.assertEqual(affine(1,1,skew=.5),(1.5,1))
        self.assertAlmostEqual(affine(1,0,angle=math.pi/2)[0],0,places=12)
        self.assertAlmostEqual(affine(1,0,angle=math.pi/2)[1],1)

    def test_parallel_edges(self):
        def edge(y):
            one=affine(0,y,angle=.34,scale=(1.5,2),skew=.29)
            two=affine(1,y,angle=.34,scale=(1.5,2),skew=.29)
            return math.dist(one,two)
        self.assertAlmostEqual(edge(0),edge(9))
        self.assertEqual(row(NEAR,perspective=False).span,row(FAR,perspective=False).span)

    def test_four_and_twelve(self):
        self.assertEqual(row(NEAR).left,(-2,2))
        self.assertEqual(row(FAR).left,(-6,6))
        self.assertEqual(row(NEAR).span,(4,0))
        self.assertEqual(row(FAR).span,(12,0))
        for depth,width in [(2,.5),(6,1/6)]:
            self.assertAlmostEqual(screen(1,depth)[0]-screen(-1,depth)[0],width)

    def test_rotation_and_travel(self):
        self.assertAlmostEqual(row(NEAR,heading=math.pi/2).at(.5)[0],2)
        self.assertEqual(row(NEAR,eye=(1,4)).at(.5),(1,6))
        for heading in (0,.13,-.8,math.pi/2,math.pi):
            cam=dict(heading=heading,eye=(-2,11))
            for y in (.28,.35,.5,.7,.8,1.):
                for x in (0.,.5,1.):
                    self.assertLess(math.dist(screen(*row(y,**cam).at(x),**cam),(x,y)),1e-12)

    def test_each_texel_once_head_on(self):
        self.assertEqual(list(row(1).centres(4)),[(-1.5,2),(-.5,2),(.5,2),(1.5,2)])
        self.assertEqual(list(row(.5).centres(12))[0],(-5.5,6))

    def test_no_horizon_division_or_invalid_samples(self):
        for y in (0,HORIZON,1.01,math.nan):
            self.assertRaises(ValueError,row,y)
        self.assertRaises(ValueError,row,.5,heading=math.inf)
        self.assertRaises(ValueError,screen,0,0)
        self.assertRaises(ValueError,row(.5).at,-.2)
        self.assertRaises(ValueError,list,row(.5).centres(0))
