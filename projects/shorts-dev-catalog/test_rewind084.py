import unittest
from random import Random
from rewind084 import HEADER, OFFSET, History, pack


class RewindLog(unittest.TestCase):
    def test_difference_is_against_anchor(self):
        states = [(10, 5), (20, 6), (20, 5), (10, 5)]
        log = History(pack(states))
        self.assertEqual([log.at(i) for i in (3,1,2,0)], [states[i] for i in (3,1,2,0)])
        self.assertEqual(log.data[log.offsets[2]], 1)
        self.assertEqual(log.offsets[-1]-log.offsets[3], 1)
        self.assertEqual(log.data[log.offsets[3]], 0)

    def test_every_tick_forward_back_and_random(self):
        rng = Random(84)
        for w in (1, 8, 9, 32):
            states = [tuple(rng.choice((0, 0, 0, 7, -18, -2**31, 2**31-1)) for _ in range(w)) for _ in range(247)]
            log = History(pack(states))
            indices = list(range(log.count))
            for order in (indices, indices[::-1], rng.sample(indices,len(indices))):
                self.assertEqual([log.at(i) for i in order], [states[i] for i in order])
            self.assertEqual(log.offsets[121]-log.offsets[120], w*4)
            for i in (-1, len(states), 2.1):
                with self.assertRaises(IndexError):
                    log.at(i)

    def test_corrupt_and_malformed(self):
        for states in ([], [()], [(0,),(2,3)], [(1.,)], [(2**31,)], [(0,)*33]):
            with self.assertRaises(ValueError):
                pack(states)
        with self.assertRaises(ValueError):
            pack([(1,)],0)
        raw = pack([(3,), (2,)])
        for bad in (b'broken', raw[:HEADER.size], raw[:-1], raw+b'xx'):
            with self.assertRaises(ValueError):
                History(bad).at(1)
        bad = bytearray(raw)
        OFFSET.pack_into(bad, HEADER.size, 0)
        with self.assertRaises(ValueError):
            History(bad)
        bad = bytearray(raw)
        bad[History(raw).offsets[1]] = 2
        with self.assertRaises(ValueError):
            History(bad).at(1)
