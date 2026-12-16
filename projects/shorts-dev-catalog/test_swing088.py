import unittest
from math import pi, dist, degrees
from swing088 import WIDTH, HEIGHT, HALF, RADIUS, LIMIT, knob, clearance, open_away, push


class DoorTest(unittest.TestCase):
    def test_knob_is_part_of_leaf(self):
        for side in (1, -1):
            first = knob(0, side)
            self.assertTrue(.98 < first[1] < 1.04)
            self.assertLess(first[2] * side, 0)
            end = knob(open_away(side,1), side)
            self.assertAlmostEqual(end[2], side * first[0])
            self.assertAlmostEqual(end[0], -side * first[2])
            for j in range(61):
                q = knob(open_away(side,j/60),side)
                self.assertAlmostEqual(dist(q,(0,first[1],0)),dist(first,(0,first[1],0)))

    def test_opening_space(self):
        self.assertAlmostEqual(clearance(.76,-RADIUS-HALF,0),0)
        self.assertLess(clearance(.76,0,0),0)
        self.assertGreater(clearance(.76,0,pi/2),0)
        self.assertLess(clearance(.76,-.76,-pi/4),0)
        self.assertGreater(clearance(.76,-.76,pi/4),0)
        self.assertGreater(clearance(.76,.76,-pi/4),0)
        self.assertGreater(clearance(WIDTH+.5,0,0),0)

    def test_impulse_then_free_motion(self):
        rows=list(push())
        self.assertEqual(len(rows),181)
        self.assertTrue(all(not q.impulse and not q.angle for q in rows[:22]))
        hit=rows[22]
        self.assertGreater(hit.impulse,0)
        self.assertLess(hit.speed,rows[21].speed)
        self.assertGreater(hit.omega,0)
        self.assertGreater(hit.arm,0)
        self.assertTrue(all(q.gap>=-1e-8 and 0<=q.angle<=LIMIT for q in rows))
        self.assertGreater(rows[-1].z,WIDTH)
        last=max(j for j,q in enumerate(rows) if q.impulse)
        self.assertGreater(rows[last+5].angle,rows[last].angle)
        self.assertLess(rows[last+5].omega,rows[last].omega)
        self.assertEqual(rows[-1].angle,LIMIT)
        self.assertEqual(rows[-1].omega,0)

    def test_damping_and_integration(self):
        slow=list(push(drag=3))
        default=list(push())
        fine=list(push(steps=32))
        self.assertGreater(degrees(default[120].angle-slow[120].angle),15)
        for j in range(181):
            self.assertLess(abs(degrees(default[j].angle-fine[j].angle)),.2)
            self.assertGreaterEqual(slow[j].gap,-1e-8)

    def test_invalid_values(self):
        for kwargs in (dict(x=0),dict(drag=-1),dict(mass=0),dict(speed=0),dict(steps=2)):
            with self.assertRaises(ValueError):
                list(push(**kwargs))
        with self.assertRaises(ValueError):
            open_away(0,.5)
        with self.assertRaises(ValueError):
            knob(float('nan'))
