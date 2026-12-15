import math
import unittest
from parcels071 import Parcel,broad,narrow,crates,dock,pairs,sphere_contact


class PackageTest(unittest.TestCase):
    def test_sizes(self):
        for bad in (0,-1,float('nan')):
            with self.assertRaises(ValueError):Parcel(0.,0.,width=bad)

    def test_rotated_bounds_include_exact_extremes(self):
        for degrees in range(-180,181,3):
            b=Parcel(-1.9,2.1,degrees)
            for coords,span in zip(zip(*b.corners()),b.bounds()[:2],strict=True):
                self.assertAlmostEqual(min(coords),span[0])
                self.assertAlmostEqual(max(coords),span[1])

    def test_turning_can_make_box_wider_or_narrower(self):
        p=Parcel(0.,0.)
        q=Parcel(0.,0.,90)
        self.assertAlmostEqual(p.bounds()[0][1],q.bounds()[1][1])
        self.assertLess(q.bounds()[0][1],p.bounds()[0][1])

    def test_window(self):
        a,b=Parcel(0.,0.,45),Parcel(1.,0.,45)
        self.assertTrue(broad(a,b))
        self.assertFalse(narrow(a,b))
        self.assertTrue(narrow(a,Parcel(.8,0.,45)))

    def test_height_matters(self):
        a=Parcel(0.,0.)
        for y,expected in ((.55,True),(.551,False)):
            b=Parcel(0.,0.,bottom=y)
            self.assertEqual(broad(a,b),expected)
            self.assertEqual(narrow(a,b),expected)

    def test_worked_set(self):
        boxes=crates()
        total,near,hit=pairs(boxes)
        self.assertEqual(list(map(len,(total,near,hit))),[66,8,2])
        self.assertEqual(hit,{(4,5),(5,6)})
        self.assertEqual(hit,{(i,j) for i,j in total if narrow(boxes[i],boxes[j])})

    def test_agree_for_sweep(self):
        for a in range(0,180,13):
            for b in range(0,180,17):
                for i in range(0,21):
                    left=Parcel(-.2,0.,a)
                    right=Parcel(i*.08,.41,b)
                    self.assertEqual(narrow(left,right),narrow(right,left))
                    if narrow(left,right):self.assertTrue(broad(left,right))

    def test_sphere_agreement(self):
        a=[0,0,0]
        self.assertIsNone(sphere_contact(a,[.501,0,0]))
        contact=sphere_contact(a,[.5,0,0])
        self.assertAlmostEqual(contact['depth'],0.)
        self.assertEqual(contact['onA'],contact['onB'])
        overlap=sphere_contact(a,[.27,.36,0])
        self.assertAlmostEqual(overlap['depth'],.05)
        self.assertAlmostEqual(math.dist(overlap['onA'],overlap['onB']),.05)
        self.assertAlmostEqual(math.dist(overlap['normal'],[.6,.8,0]),0.)

    def test_no_direction_on_same_centre(self):
        with self.assertRaises(ValueError):sphere_contact([1,1,1],[1,1,1])
        with self.assertRaises(ValueError):sphere_contact([0,0,0],[2,0,0],r=-.1)

    def test_gap_between_forks(self):
        item=Parcel(0.,0.,width=.5,depth=.4)
        self.assertTrue(narrow(item,dock(True)[0]))
        self.assertFalse(any(narrow(item,p) for p in dock(False)))
        pushed=Parcel(0.,.4,width=.5,depth=.4)
        self.assertTrue(narrow(pushed,dock(False)[2]))


if __name__=='__main__':unittest.main()
