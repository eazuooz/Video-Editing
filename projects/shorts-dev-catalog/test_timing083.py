import unittest
from itertools import groupby
from fractions import Fraction
from timing083 import STEP, TOTAL, ticks, expand, validate


class Cadence(unittest.TestCase):
    def test_five_originals(self):
        stamps = [STEP*k for k in range(1400,1405)]
        out = expand(stamps)
        validate(stamps, out)
        self.assertEqual([len(list(g)) for _,g in groupby(out)], [2,3,2,3,2])
        self.assertEqual(Fraction(len(out),60), Fraction(len(stamps),25))

    def test_clock_and_right_edge(self):
        for n in range(1,TOTAL+1):
            self.assertLessEqual(abs(Fraction(ticks(n),60)-Fraction(n,25)), Fraction(1,150))
        stamps = list(range(0,STEP*TOTAL,STEP))
        out = expand(stamps)
        validate(stamps, out)
        self.assertEqual(stamps, [v for v,g in groupby(out)])
        self.assertEqual(out[-1],(TOTAL-1)*STEP)

    def test_invalid_cut(self):
        for bad in [[], [0,0], [17], [STEP,0], [-STEP], [0,STEP*2], [STEP*TOTAL], [False]]:
            with self.assertRaises(ValueError):
                expand(bad)
        for bad in [0,1.5,-1,TOTAL+1,True]:
            with self.assertRaises(ValueError):
                ticks(bad)

    def test_no_replay_even_if_length_matches(self):
        stamps = [0,STEP,STEP*2]
        out = expand(stamps)
        for altered in (out[:-1],out+[out[-1]],out[:2]+[0]+out[3:],out[::-1]):
            with self.assertRaises(ValueError):
                validate(stamps,altered)
