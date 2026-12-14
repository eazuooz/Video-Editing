import unittest
from weave046 import geometry, centre, highlights, weave, stair
from fractions import Fraction


class FoxTiles(unittest.TestCase):
    def test_remove_only_the_inner_corner_neighbour(self):
        g = geometry()
        self.assertEqual(set(g["doubled"]) - set(g["diagonal"]), {g["remove"]})
        self.assertEqual(set(g["diagonal"]), set(g["doubled"]) - {g["remove"]})
        self.assertEqual(len(g["diagonal"]), 10)
        self.assertTrue({(1, 0), (2, 1)} <= set(g["diagonal"]))

    def test_equal_endpoints_distinct_stairs(self):
        g = geometry()
        a,b = g["diagonal"],g["uneven"]
        self.assertEqual((a[0],a[-1],len(a)),(b[0],b[-1],len(b)))
        self.assertEqual(set(a) ^ set(b), {(5, 2), (5, 3)})
        self.assertEqual(g["bend"][-1], (9, 3))

    def test_constant_ink_during_eye_shift(self):
        self.assertEqual([centre(highlights(k)) for k in range(3)], [0, Fraction(1, 2), 1])
        self.assertEqual({sum(highlights(k)) for k in range(3)}, {252})
        with self.assertRaises(ValueError):
            centre((206, 206))

    def test_dither_keeps_two_inks_and_extremes(self):
        for n in range(5):
            area = "".join(weave(n))
            self.assertEqual((area.count("+"),area.count("-")), (4*n,16-4*n))
        self.assertEqual(weave(2), ("+-+-","-+-+","+-+-","-+-+"))
        for func, arg in [(weave,5), (highlights,-1), (stair,(1,0,2))]:
            with self.assertRaises(ValueError):
                func(arg)
