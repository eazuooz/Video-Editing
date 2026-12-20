"""CPU-only tests of the virtual shell switch, with no production files."""
from math import inf, nan, nextafter
import unittest

import shell114 as shell


class TargetSpeed(unittest.TestCase):
    def test_d3_one_update_can_cross_target_and_reverse(self):
        change = shell.adjust(4, 1, 2, bounded=False)
        self.assertEqual((change.gap, change.applied_gain, change.correction), (-3, 2, -6))
        self.assertEqual(change.speed, -2)
        self.assertTrue(change.overshoot)

    def test_d3_crossing_target_does_not_always_reverse(self):
        small = shell.adjust(4, 1, 1.25, bounded=False)
        self.assertEqual(small.speed, .25)
        self.assertTrue(small.overshoot)
        self.assertFalse(shell.adjust(1, 1, 2, bounded=False).overshoot)

    def test_d3_bound_moves_toward_target_in_either_direction(self):
        for current, target in [(4, 1), (1, 4), (1, 1)]:
            for gain in (0, .25, .5, 1, 1.25, 2):
                with self.subTest(current=current, target=target, gain=gain):
                    change = shell.adjust(current, target, gain)
                    self.assertFalse(change.overshoot)
                    self.assertLessEqual(abs(change.correction), abs(target-current))
                    self.assertEqual(change.applied_gain, min(gain, 1))
                    if gain >= 1:
                        self.assertEqual(change.speed, target)
        self.assertEqual(shell.adjust(4, 1, .5).speed, 2.5)
        self.assertEqual(shell.adjust(4, 1, 2).speed, shell.WATER)


class SwitchTests(unittest.TestCase):
    def test_d2_d4_same_start_different_first_step(self):
        self.assertEqual((shell.AIR, shell.WATER), (4, 1))
        early = shell.run(split=False)
        self.assertEqual(early.moves[-1].proposed, 3)
        self.assertEqual(early.contact, .75)
        self.assertEqual(early.sample(1).score, 1)
        self.assertEqual(shell.run().sample(1).score, 0)

    def test_d5_boundary_splits_time_and_emits_once(self):
        run = shell.run()
        air, water = run.moves[:2]
        self.assertEqual((air.start, air.end, water.start, water.end), (0, .25, .25, 1))
        self.assertEqual([run.depth(t) for t in (0, .125, .25, .5, 1)], [-1, -.5, 0, .25, .75])
        self.assertEqual([run.sample(t).splashes for t in (.24, .25, .25, .26, 1)], [0, 1, 1, 1, 1])
        self.assertEqual(run.sample(.125).remaining, 3)

    def test_d6_endpoints_skip_switch(self):
        missed = shell.run(endpoints=True)
        self.assertEqual([missed.depth(t) for t in range(4)], [-1, .75, 1.75, 2.75])
        self.assertEqual(missed.depth(2.25), 2)
        self.assertIsNone(missed.contact)
        self.assertEqual(missed.sample(5).score, 0)
        self.assertEqual(missed.depth(5), 3)
        self.assertIsNotNone(shell.run(2.05, endpoints=True).contact)
        self.assertIsNone(shell.run(2.11, endpoints=True).contact)

    def test_d7_first_contact_stops_the_centre(self):
        run = shell.run()
        move = run.moves[-1]
        self.assertEqual((move.depth, move.proposed, move.checked, move.stop), (1.75, 2.75, 2.75, 2))
        self.assertEqual((move.start, move.end, run.contact), (2, 2.25, 2.25))
        self.assertEqual([run.sample(t).score for t in (2.24, 2.25, 2.26, 12)], [0, 1, 1, 1])
        self.assertEqual((run.depth(3), run.sample(5).remaining), (2, 1))

    def test_cap_clips_segment_before_testing_contact(self):
        below = shell.run(nextafter(2., 0.))
        self.assertIsNone(below.contact)
        self.assertLess(below.moves[-1].stop, 2)
        for limit in (2, 2.01, 3):
            self.assertEqual(shell.run(limit).contact, 2.25)

    def test_d8_d9_three_limits_and_identical_entry_event(self):
        runs = [shell.run(n) for n in (3, 1, 0)]
        self.assertEqual([r.moves[-1].end for r in runs], [2.25, 1.25, .25])
        self.assertEqual([r.depth(5) for r in runs], [2, 1, 0])
        self.assertEqual([r.sample(.25).splashes for r in runs], [1, 1, 1])
        self.assertEqual([r.sample(5).score for r in runs], [1, 0, 0])
        self.assertEqual(len(runs[-1].moves), 1)

    def test_d1_d10_d11_late_picture_never_delays_game_events(self):
        run = shell.run()
        late = run.sample(2.25, delay=1)
        self.assertEqual((late.picture_time, late.picture, late.centre, late.score), (1.25, 1, 2, 1))
        self.assertEqual(run.sample(3.25, delay=1).picture, 2)
        self.assertEqual(run.sample(2.25).picture, 2)
        for t in (3.25, 0, .25, 2.25, 1, 1.25, 8):
            normal = run.sample(t)
            late = run.sample(t, delay=1)
            self.assertEqual((normal.centre, normal.score, normal.splashes),
                             (late.centre, late.score, late.splashes))
            self.assertEqual(normal.picture, normal.centre)
            if t <= 1:
                self.assertEqual(late.picture, -1)

    def test_invalid_inputs(self):
        for value in (-1, inf, nan):
            with self.assertRaises(ValueError):
                shell.run(value)
            with self.assertRaises(ValueError):
                shell.run().sample(value)
            with self.assertRaises(ValueError):
                shell.run().sample(1, value)
            with self.assertRaises(ValueError):
                shell.adjust(4, 1, value)
        with self.assertRaises(ValueError):
            shell.run(4)


if __name__ == '__main__':
    unittest.main()
