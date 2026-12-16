import unittest
from math import pi
from rail096 import track, push, ride, drive, roll, LOOP, HALF_BASE, floor


class CartTests(unittest.TestCase):
    def test_stopped_or_hidden_wheel_does_not_drive_the_path(self):
        for j in range(-60,181):
            s=j*LOOP/60
            normal=drive(s)
            for other in (drive(s,visible=False),drive(s,animate=False)):
                self.assertEqual(normal.centre,other.centre)
            self.assertAlmostEqual(normal.angle,2*pi*j/60)
            self.assertEqual(drive(s,animate=False).angle,0)
        self.assertAlmostEqual(roll(2*LOOP,.64),2*pi)
        self.assertFalse(drive(1,visible=False).visible)

    def test_heading_and_arc(self):
        self.assertEqual(track(3),(3,0.,0.))
        for v,w in zip(track(pi*2,.25),(4,4,pi/2)):
            self.assertAlmostEqual(v,w)
        self.assertAlmostEqual(track(pi*2,-.25)[1],-4.)
        self.assertAlmostEqual(track(3,1e-10)[0],3.)

    def test_ride(self):
        frames=list(ride(240))
        for x,contact,h in frames:
            self.assertEqual(contact,(floor(x-HALF_BASE),floor(x+HALF_BASE)))
        self.assertEqual(frames[0][1:],((0.,0.),(0.,0.)))
        self.assertEqual(frames[120][1],(0.,0.))
        self.assertGreater(max(abs(y) for _,_,hs in frames[120:132] for y in hs),.01)
        self.assertLess(max(map(abs,frames[-1][2])),.001)
        self.assertTrue(all(row[0]==frames[-1][0] for row in frames[120:]))

    def test_contact(self):
        self.assertEqual(push(2,50,100)[:2],(4.,4.))
        self.assertEqual(push(2,100,100)[:2],(2.,2.))
        self.assertEqual(push(2,50,100,touching=False),(0.,0.,0.))
        self.assertEqual(push(0,50,100),(0.,0.,0.))

    def test_invalid(self):
        with self.assertRaises(ValueError):push(2,0,1)
        with self.assertRaises(ValueError):roll(2,0)
        with self.assertRaises(ValueError):track(float('nan'))
        with self.assertRaises(ValueError):list(ride(10,1))
