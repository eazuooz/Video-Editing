import math
import unittest
from balls070 import Disc, address, candidates, displaced, lit, nearby, reference, room, separate, touch


class Cleaner(unittest.TestCase):
    def test_diagonal_and_negative_coordinates(self):
        a,b=Disc(-.08,-.08,.25),Disc(.08,.08,.25)
        self.assertEqual(address(a,.5),(-1,-1))
        self.assertEqual(address(b,.5),(0,0))
        self.assertEqual(nearby([a,b],.5),{(0,1)})

    def test_big_radius_beyond_one_neighbor_in_either_order(self):
        a,b=Disc(.49,0,.25),Disc(1.21,0,.55)
        for ab in ([a,b],[b,a]):
            self.assertEqual(nearby(ab,.5),{(0,1)})

    def test_centers_and_radii(self):
        a=Disc(0,0,.25)
        self.assertTrue(touch(a,Disc(.50,0,.25)))
        self.assertFalse(touch(a,Disc(.51,0,.25)))
        self.assertTrue(touch(a,Disc(.51,0,.26)))

    def test_candidate_without_contact(self):
        ds=[Disc(.01,.01,.25),Disc(.98,.98,.25)]
        self.assertEqual(list(candidates(ds,.5)),[(0,1)])
        self.assertEqual(nearby(ds,.5),set())

    def test_exact_sets_and_counts(self):
        for n in (0,1,20,100):
            for w in (.15,.5,1.5):
                for seed in range(5):
                    ds=room(n,2,seed)
                    ids=list(candidates(ds,w))
                    self.assertEqual(len(ids),len(set(ids)))
                    self.assertEqual(reference(ds),nearby(ds,w))
        many=room()
        self.assertEqual(len(list(candidates(many,.5))),676)
        self.assertEqual(len(nearby(many,.5)),242)
        self.assertEqual(reference(many),nearby(many,.5))

    def test_cluster_can_cost_all_pairs(self):
        ds=room(256,.18)
        self.assertEqual(len(list(candidates(ds,.5))),32640)
        self.assertEqual(reference(ds),nearby(ds,.5))

    def test_equal_displacement(self):
        for x in [0,.4,.5,.6]:
            a,b=separate(Disc(0,0,.25),Disc(x,0,.25))
            self.assertAlmostEqual(a.x+b.x,x)
            self.assertAlmostEqual(b.x-a.x,max(.5,x))
            self.assertEqual((a.z,b.z),(0,0))

    def test_light_footprints(self):
        self.assertTrue(lit(-1,0,1,'circle'))
        self.assertFalse(lit(-1,0,1,'fan'))
        self.assertTrue(lit(.5,.5,1,'fan'))
        self.assertFalse(lit(.5,.51,1,'fan'))
        for x in (-.25,0,.5,1,1.25):self.assertTrue(lit(x,0,1,'strip'))
        for x in (-.26,1.26):self.assertFalse(lit(x,0,1,'strip'))
        self.assertFalse(lit(1.2,.2,1,'strip'))

    def test_exponential_decay_is_frame_independent(self):
        for hz in (30,60,120):
            x=0
            v=2
            for _ in range(hz):
                dx,v=displaced(1/hz,v,math.log(2))
                x+=dx
            self.assertAlmostEqual(v,1)
            self.assertAlmostEqual(x,1/math.log(2))
        self.assertEqual(displaced(.5,2,0),(1,2))

    def test_invalid(self):
        for v in [0,-1,math.nan,math.inf]:
            with self.assertRaises(ValueError):Disc(0,0,v)
            with self.assertRaises(ValueError):address(Disc(1,1,1),v)
        with self.assertRaises(ValueError):displaced(-1,1,0)
        with self.assertRaises(ValueError):lit(0,0,1,'unknown')
