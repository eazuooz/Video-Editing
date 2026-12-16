from unittest import TestCase
from timing094 import TOTAL,stamp,expand,validate,ticks

class NativePairs(TestCase):
    def test_exact_pairs(self):
        src=[stamp(i) for i in range(570,637)]
        out=expand(src)
        self.assertEqual(len(out),ticks(67))
        self.assertEqual(out[::2],src)
        self.assertEqual(out[1::2],src)
        validate(src,out)
        for broken in (out[1:],out[:-1],out[::-1],out+out[-1:]):
            with self.assertRaises(ValueError):
                validate(src,broken)

    def test_reject_adjacent_error(self):
        for seq in [[], [0,0], [512,0], [1], [0,1024], [512*TOTAL], [False]]:
            with self.assertRaises(ValueError):
                expand(seq)
        self.assertEqual(stamp(TOTAL-1),621056)
        for arg in (TOTAL,-1,True):
            with self.assertRaises(ValueError):
                stamp(arg)
