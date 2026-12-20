import unittest
from pulse147 import duel, at, report


class TestPulse(unittest.TestCase):
    def test_pause_between_inputs(self):
        self.assertEqual(at(0, 60, [(0, "draw")]), at(59, 60, [(0, "draw"), (60, "step")]))
        self.assertEqual(at(240, 60, []).tick, 0)

    def test_milestones(self):
        self.assertEqual([(duel(t).cell, duel(t).taps) for t in (10, 11, 20, 21, 24, 25, 55)],
                         [(0,0), (1,0), (1,0), (2,0), (2,0), (2,1), (2,1)])
        self.assertEqual(duel(10).progress, 9)
        self.assertEqual(duel(21).progress, 0)

    def test_wall_clock_independent_of_display_rate(self):
        for fps in (24, 30, 60, 120):
            frame = (fps*5 + 3)//4
            self.assertEqual(at(frame, fps), duel(25))
            self.assertEqual(at(frame-1, fps).taps, 0)
        self.assertEqual(at(37, 30), duel(24))
        self.assertEqual(report()["firstHitAt60"], 75)
        self.assertTrue(report()["sameEnd"])

    def test_invalid(self):
        for a in (-1, .33):
            with self.assertRaises(ValueError):
                duel(a)
        with self.assertRaises(ValueError):
            at(0, 0)
