import unittest
from math import dist, comb
import bezier063 as b


class Construction(unittest.TestCase):
    def test_same_fraction_through_every_level(self):
        rows=b.net(((0,0),(4,8),(8,0)),.5)
        self.assertEqual(rows[1],((2,4),(6,4)))
        self.assertEqual(rows[2],((4,4),))
        self.assertNotIn((4,8),rows[-1])

    def test_closed_form_independent_oracle(self):
        pts=((0,0,0),(0,2,3),(4,-3,6),(4,0,10))
        for n in (1,2,3):
            for t in (0,.17,.5,.88,1):
                exact=tuple(sum(p[k]*comb(n,i)*t**i*(1-t)**(n-i) for i,p in enumerate(pts[:n+1])) for k in range(3))
                self.assertLess(dist(b.point(pts[:n+1],t),exact),1e-12)

    def test_degenerate_case(self):
        pts=((2,4),(2,4),(2,4))
        self.assertEqual(b.at_distance(b.route(pts,8),.67),(2,4))
        self.assertEqual(b.point(((0,0),(2,2),(8,8)),.5),(3,3))

    def test_clock_is_separate_from_distance(self):
        table=b.route(((0,0),(0,0),(8,0)))
        self.assertEqual(b.point(((0,0),(0,0),(8,0)),.5)[0],2)
        self.assertAlmostEqual(b.at_distance(table,.5)[0],4)
        self.assertAlmostEqual(b.clock(.25),.15625)
        for t in (0,.5,1):self.assertAlmostEqual(b.clock(t),t)

    def test_bad_inputs(self):
        for controls in ([],[(0,0)],[(0,1),(2,)],[(0,0),(0,float('inf'))]):
            with self.assertRaises(ValueError): b.net(controls,.5)
        for t in (-1,1.1,float('nan')):
            with self.assertRaises(ValueError): b.clock(t)
        with self.assertRaises(ValueError):b.route([(0,1),(1,0)],0)
