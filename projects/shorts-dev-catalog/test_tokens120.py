import itertools
from fractions import Fraction
import unittest
import tokens120 as t


class NumberedTokens(unittest.TestCase):
    def test_small_strings(self):
        for n in range(0, 8):
            for length in range(1, 5):
                hits=sum('0'*length in ''.join(r) for r in itertools.product('01', repeat=n))
                self.assertEqual(t.drought(n, length, 2), Fraction(hits,2**n))

    def test_distinguish_at_least_and_over(self):
        self.assertGreater(t.drought(1000,30), Fraction(3,4))
        self.assertAlmostEqual(float(t.drought(1000,31)),.70432167,places=7)

    def test_two_bags(self):
        rows=[tuple([2,3,4,5,6,7][:i]+[1]+[2,3,4,5,6,7][i:]) for i in range(7)]
        gaps=[t.between(a,b) for a in rows for b in rows]
        self.assertEqual((min(gaps),max(gaps)),(0,12))
        self.assertEqual(gaps.count(12),1)
        self.assertEqual(gaps.count(0),1)
        self.assertEqual(t.report()['unaligned'].count(1),2)

    def test_independent_critical_control(self):
        r=t.rising()
        self.assertEqual(r['ladder'],[10,19,28,37,46,55,64,73,82,91,100])
        self.assertEqual(r['conditionalPairPct'],1)
        self.assertAlmostEqual(r['meanPercent'],26.4428,places=4)
        self.assertAlmostEqual(r['independentPairPct'],6.992,places=3)
        self.assertLess(abs(1/r['tripleRateRatio']-7),.01)
        self.assertEqual(t.rising(100,1)['tripleRateRatio'],1)

    def test_invalid(self):
        with self.assertRaises(ValueError):t.between((1,1),t.LAST)
        with self.assertRaises(ValueError):t.rising(10,0)
        with self.assertRaises(ValueError):t.drought(7,0)
