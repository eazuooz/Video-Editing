import unittest
from dataclasses import replace
from slots094 import FRIDGE, COUNTER, SEAT, START, use
import timing094 as clock


class KitchenTests(unittest.TestCase):
    def test_position_and_facing_rotate_with_furniture(self):
        for i, slot in enumerate(((1, 0), (2, 1), (1, 2), (0, 1))):
            step = use(replace(FRIDGE, turns=i), START)[0]
            self.assertEqual(step.state.tile, slot)
            sight = tuple(x + dx for x, dx in zip(step.state.tile, step.state.facing))
            self.assertEqual(sight, FRIDGE.center)

    def test_same_resident_different_gestures(self):
        user = START
        for item, gesture, counts in [(FRIDGE, 'reach', (1, 0)),
                                      (COUNTER, 'prepare', (0, 0)),
                                      (SEAT, 'sit', (0, 2))]:
            path = use(item, user)
            self.assertEqual([x.phase for x in path], ['walk', gesture, 'finish'])
            for x in path[:2]:
                self.assertEqual((x.state.food, x.state.rest), (user.food, user.rest))
            user = path[-1].state
            self.assertEqual((user.food, user.rest), counts)

    def test_no_slot_or_no_food(self):
        for trace in [use(SEAT, START, {SEAT.stand}), use(COUNTER, START)]:
            self.assertEqual([(s.phase, s.state) for s in trace], [('unavailable', START)])

    def test_new_gesture_needs_implementation(self):
        with self.assertRaises(ValueError):
            use(replace(SEAT, action='float'), START)

    def test_one_picture_per_two_ticks(self):
        times = [clock.stamp(i) for i in range(572, 640)]
        out = clock.expand(times)
        self.assertEqual(clock.ticks(68), len(out))
        clock.validate(times, out)
        for bad in [out[1:], out + out[-1:], out[2:]+out[:2], list(reversed(out))]:
            with self.assertRaises(ValueError):
                clock.validate(times, bad)
        with self.assertRaises(ValueError):
            clock.expand(times[:4] + times[5:])
        with self.assertRaises(ValueError):
            clock.stamp(1214)

if __name__ == '__main__':
    unittest.main()
