import unittest
from fractions import Fraction as Q
import airtime056 as air


class JumpTests(unittest.TestCase):
    def test_same_floor_symmetry(self):
        for n in range(61):
            left = air.state_at('uniform', Q(n, 60))
            right = air.state_at('uniform', Q(60 - n, 60))
            self.assertEqual(left.height, right.height)
            self.assertEqual(left.speed, -right.speed)
            self.assertEqual(left.height, Q(n * (60 - n), 900))

    def test_quick_drop_does_not_move_apex(self):
        for n in range(31):
            self.assertEqual(air.state_at('uniform', Q(n, 60)), air.state_at('quick_drop', Q(n, 60)))
        self.assertEqual(air.state_at('quick_drop', Q(45, 60)), air.State(Q(3, 4), 0, -8))
        self.assertEqual(air.state_at('uniform', Q(45, 60)).height, Q(3, 4))

    def test_sustain_is_not_a_landing_boost(self):
        self.assertEqual(air.state_at('sustain', Q(11, 100)).speed, 4)
        self.assertEqual(air.peak('sustain'), air.State(Q(61, 100), Q(36, 25), 0))
        self.assertEqual(air.duration('sustain') - air.peak('sustain').t, Q(3, 5))

    def test_gravity_change_is_local_and_symmetric(self):
        for i, (y, v) in enumerate([(0, 4), (Q(3,4), 2), (Q(9,8), 1), (Q(5,4), 0),
                                   (Q(9,8), -1), (Q(3,4), -2), (0, -4)]):
            self.assertEqual(air.state_at('peak_assist', Q(i,4)), air.State(Q(i,4), y, v))

    def test_no_early_contact_or_underground_feet(self):
        for key in air.PATHS:
            ticks = int(air.duration(key)*300)
            self.assertTrue(all(air.state_at(key, Q(i,300)).height > 0 for i in range(1,ticks)))
            self.assertEqual(air.state_at(key, air.duration(key)).height, 0)
            self.assertEqual(air.state_at(key, 2), air.State(2, 0, 0))

    def test_identical_input_since_apex(self):
        for name in ['uniform', 'peak_assist']:
            top = air.peak(name)
            for ticks in range(31):
                delta = Q(ticks, 60)
                self.assertEqual(air.correction(name, top.t + delta), delta)
        self.assertEqual(air.correction('uniform', 2), Q(1,2))
        self.assertEqual(air.correction('peak_assist', 2), Q(3,4))
        self.assertFalse(air.on_target(Q(1,2)))
        self.assertTrue(air.on_target(Q(3,4)))

    def test_velocity_before_height(self):
        self.assertEqual(air.integration(4), [air.State(0, 0, 4),
                         air.State(Q(1,4), Q(1,2), 2), air.State(Q(1,2), Q(1,2), 0)])
        for hz in (4, 8, 60):
            self.assertEqual(air.integration(hz)[-1], air.State(Q(1,2), 1-Q(2,hz), 0))

    def test_bad_inputs_are_refused(self):
        for freq in (0, 1, 2.5, 15, -8):
            with self.assertRaises(ValueError):
                air.integration(freq)
        with self.assertRaises(ValueError):
            air.state_at('uniform', -1)
        with self.assertRaises(ValueError):
            air.correction('quick_drop', 0)
