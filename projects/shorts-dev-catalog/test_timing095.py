from unittest import TestCase
from timing095 import TOTAL,stamp,expand,validate,ticks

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
        for seq in [[], [0,0], [33,0], [1], [0,67], [300267], [False]]:
            with self.assertRaises(ValueError):
                expand(seq)
        self.assertEqual(stamp(TOTAL-1),300234)
        for arg in (TOTAL,-1,True):
            with self.assertRaises(ValueError):
                stamp(arg)

    def test_sub_millisecond_clock(self):
        self.assertEqual([stamp(i) for i in range(5)],[0,33,67,100,133])
        skip=next(i for i in range(TOTAL) if stamp(i)!=round(i*100/3))
        original=[stamp(i)for i in range(skip-1,skip+2)]
        validate(original,expand(original))
        original[1]=round(skip*100/3)
        with self.assertRaises(ValueError):
            expand(original)
