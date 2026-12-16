from herd082 import *
from math import sin,cos,radians
from itertools import combinations
from unittest import TestCase

WIDTH=.4867685


def axes(p):
    a=radians(p.yaw)
    return [(cos(a),-sin(a)),(sin(a),cos(a))]


def support(pair,x,z):
    (a,b),(c,d)=pair
    return .5*LENGTH*(abs(a*x+b*z)*WIDTH+abs(c*x+d*z))


def separate(a,b):
    ax,bx=axes(a),axes(b)
    return any(abs((a.x-b.x)*x+(a.z-b.z)*z)>support(ax,x,z)+support(bx,x,z)
               for x,z in ax+bx)


def on_face(face,x,z):
    return all((bx-ax)*(z-az)-(bz-az)*(x-ax)>=-1e-10
               for (ax,az),(bx,bz) in zip(face,face[1:]+face[:1]))


class TestBanks(TestCase):
    def test_mesh(self):
        for h in (NARROW,WIDE,OPEN):
            tiles=list(triangles(h))
            self.assertEqual(len(tiles),14)
            for x,z in product((-5.01,-5,-h,-h+.01,0,h,h+.01,5,5.01),(-8,-2,-1.7,-1.699,0,1.699,1.7,2,8,8.01)):
                self.assertEqual(any(on_face(face,x,z) for face in tiles),ground(h,x,z))

    def test_shore_endpoint_and_gap(self):
        for a,b in [((2,-2),(2,2)),((2,-RIVER),(0,0)),((0,-.2),(3,RIVER)),((2,0),(0,0))]:
            self.assertFalse(direct(NARROW,a,b))
            self.assertFalse(direct(NARROW,b,a))
        self.assertTrue(direct(NARROW,(3,RIVER),(2,RIVER)))
        self.assertTrue(direct(NARROW,(NARROW,-2),(NARROW,2)))
        self.assertTrue(direct(NARROW,(-3,-4),(3,4)))
        self.assertFalse(direct(NARROW,(0,-7),(6,-7)))

    def test_counts_change_by_row(self):
        for h,outer in [(NARROW,4),(WIDE,2),(OPEN,0)]:
            self.assertEqual(counts(h,.5),(3*outer,3*outer))
            self.assertEqual([counts(h,p)[0] for p in (0,.25,.42,.5,.58,.75,1)],
                             [0,outer,outer*2,outer*3,outer*2,outer,0])
            self.assertEqual(counts(h,0),counts(h,1))
            self.assertEqual(counts(h,.23),(0,outer*2))
            self.assertEqual(counts(h,.77),(0,outer*2))
            for j in (-2,-1,0,1,2):
                self.assertAlmostEqual(lane(h,j),-lane(h,-j))
                self.assertLessEqual(abs(lane(h,j)),h-MARGIN)
        self.assertRaises(ValueError,formation,NARROW,1.1)
        self.assertRaises(ValueError,lane,1.01,1)
        self.assertRaises(ValueError,lane,WIDE,-3)

    def test_all_bodies_cross_without_overlap(self):
        for h in (NARROW,WIDE,OPEN):
            for step in range(1001):
                poses=formation(h,step/1000)
                self.assertEqual(len(poses),15)
                for p in poses:
                    (i,j),(k,l)=axes(p)
                    for a,b in product((-.5,.5),repeat=2):
                        x=p.x+LENGTH*(a*i*WIDTH+b*k)
                        z=p.z+LENGTH*(a*j*WIDTH+b*l)
                        self.assertTrue(ground(h,x,z),(p,x,z))
                    if step in (0,1000):
                        self.assertEqual((p.x,p.yaw),(p.slot,0))
                for a,b in combinations(poses,2):
                    if abs(a.z-b.z)<1.1 and abs(a.x-b.x)<1.1:
                        self.assertTrue(separate(a,b),(a,b))

    def test_walk_distance(self):
        self.assertAlmostEqual(travel(NARROW,0,END)-travel(NARROW,0,START),END-START)
        self.assertGreater(travel(NARROW,2,END),travel(WIDE,2,END))
        self.assertGreater(travel(WIDE,2,END),travel(OPEN,2,END))
        self.assertRaises(ValueError,travel,NARROW,2,-7.1)
        self.assertRaises(ValueError,travel,WIDE,-1,7.1)
