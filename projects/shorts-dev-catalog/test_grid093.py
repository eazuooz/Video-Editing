from fractions import Fraction
import unittest
from grid093 import clock_reading
from score093 import pose, TICKS


class CaptionTest(unittest.TestCase):
    def test_clock_conversion_includes_both_ends(self):
        states = [pose(i,t) for i in (58,59) for t in range(TICKS[i]+1)]
        for s in states:
            delta = round(15 * (s['id']-58 + Fraction(s['tick'], TICKS[s['id']])))
            self.assertEqual(clock_reading(s),f'180 + {delta} = {180+delta}밀리초')
            self.assertEqual(s['offset'],30+delta)
        self.assertEqual(states[-1]['common'],210)
        self.assertEqual(states[-1]['offset'],60)
        self.assertEqual(states[-1]['confirmed'],0)
