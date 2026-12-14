import unittest
from streams060 import PRIZES, step, trace


class TwoClocks(unittest.TestCase):
    def test_orbit(self):
        for seed in range(1, 5):
            draws = trace(seed, ['chest'] * 4)
            self.assertEqual({r.after for r in draws}, {1, 2, 3, 4})
            self.assertEqual(draws[-1].after, seed)
            self.assertEqual(trace(seed, ['chest'] * 4), draws)

    def test_one_tick(self):
        self.assertEqual([r.after for r in trace(1, ['chest'] * 4)], [2, 4, 3, 1])
        self.assertEqual([r.after for r in trace(2, ['chest'] * 4)], [4, 3, 1, 2])

    def test_same_clock_extra_request(self):
        order = ['chest', 'sparkle', 'chest']
        shared = trace(1, order)
        self.assertEqual([r.prize for r in shared], ['gem', 'sparkle', 'pearl'])
        self.assertEqual([r.after for r in shared], [2, 4, 3])
        split = trace(1, order, split=True)
        self.assertEqual([r.after for r in split], [2, 2, 4])
        self.assertEqual([r for r in split if r.who == 'chest'], trace(1, ['chest'] * 2))
        for seed in range(1, 5):
            for i in range(10):
                both = trace(seed, ['chest'] + ['sparkle'] * i + ['chest'], split=True)
                self.assertEqual([both[0], both[-1]], trace(seed, ['chest'] * 2))

    def test_same_number_different_reward(self):
        other = trace(1, ['chest', 'chest'], prizes=('crown', 'gem', 'pearl', 'apple'))
        self.assertEqual(other[-1].after, 4)
        self.assertEqual(other[-1].prize, 'apple')
        self.assertEqual(PRIZES[3], 'crown')

    def test_invalid(self):
        for v in (0, 5, True, 2.0, '3'):
            with self.assertRaises(ValueError):
                step(v)
        with self.assertRaises(ValueError):
            trace(1, ['loot'])
        with self.assertRaises(ValueError):
            trace(1, [], prizes=PRIZES[:3])
