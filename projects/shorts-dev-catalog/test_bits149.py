import unittest
from bits149 import card, expand, read_card, report, shrink, sprite, NAME


class TestCard(unittest.TestCase):
    def test_all_inks_and_lane_order(self):
        self.assertEqual(set(sprite()), {0,1,2,3})
        self.assertEqual(shrink([0,1,2,3]*256), bytes([228])*256)
        self.assertEqual(expand(shrink(sprite())), sprite())

    def test_byte_budget(self):
        self.assertEqual(report()['free'], 21)
        self.assertEqual(len(card("가"*10)), 300)
        with self.assertRaises(ValueError):
            card("가"*10+"x")

    def test_round_trip(self):
        self.assertEqual(read_card(card(NAME)), (sprite(),NAME))
        with self.assertRaises(ValueError):
            read_card(card(NAME)[:-1])
        with self.assertRaises(ValueError):
            expand(bytes(255))

    def test_reject_fifth_ink(self):
        with self.assertRaises(ValueError):
            shrink([4]*1024)
