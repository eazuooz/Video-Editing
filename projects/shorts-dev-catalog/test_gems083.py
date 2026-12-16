from math import dist, comb
from unittest import TestCase
import gems083 as g


class TestFlight(TestCase):
    def test_half(self):
        a,b,c,d = g.levels(.5)
        self.assertEqual(a, g.ARCH)
        self.assertEqual(b, ((-4,3,0),(0,5,0),(4,3,0)))
        self.assertEqual(c, ((-2,4,0),(2,4,0)))
        self.assertEqual(d, ((0,4,0),))
        self.assertEqual(max(p[1] for p in g.arc()), 4)

    def test_construction(self):
        for t in (.35,.5,.8):
            rows = g.levels(t)
            for before, after in zip(rows, rows[1:]):
                for a,b,p in zip(before[:-1], before[1:], after, strict=True):
                    self.assertAlmostEqual(dist(a,p)/dist(a,b),t)

    def test_midpoints_fixed_per_launch(self):
        curves = [g.throw(i) for i in range(25)]
        self.assertEqual(len(set(curves)),25)
        for seed, control in enumerate(curves):
            self.assertEqual(control, g.throw(seed))
            path = g.arc(control)
            self.assertEqual((path[0],path[-1]), (g.START,g.END))
            self.assertTrue(all(a[0] < b[0] for a,b in zip(path,path[1:])))
            for j,p in enumerate(path):
                t = j/60
                expected = tuple(sum(comb(3,k)*(1-t)**(3-k)*t**k*pt[i]
                                     for k,pt in enumerate(control)) for i in range(3))
                self.assertLess(dist(p,expected),1e-12)
                self.assertLess(dist(p,g.position(1-t, control[::-1])),1e-12)

    def test_clock(self):
        a,b,c,d = g.intervals(steps=10)[:4]
        self.assertGreater(a,b)
        self.assertTrue(all(abs(v-.8)<1e-10 for v in g.intervals(g.DIRECT,10)))
        self.assertAlmostEqual(g.intervals()[0],g.intervals()[-1])

    def test_outside(self):
        for t in (-.01, 1.01, float("nan")):
            with self.assertRaises(ValueError):g.position(t)
        with self.assertRaises(ValueError):g.arc(steps=0)
        with self.assertRaises(ValueError):g.position(.5,g.ARCH[:3])
