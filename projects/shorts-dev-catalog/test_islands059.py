import unittest
from islands059 import Trip, note, resume


class IslandPaperTest(unittest.TestCase):
    def test_checkpoints(self):
        for island in range(1, 6):
            for apples in range(10):
                for stamp in (1, 2):
                    saved = note(Trip(island, apples, 'mine', 3), stamp)
                    self.assertEqual(resume(saved), Trip(island, apples, 'pier', 0))
                    for i, old in enumerate(saved):
                        for digit in "0123456789":
                            if digit != old:
                                with self.assertRaises(ValueError):
                                    resume(saved[:i] + digit + saved[i+1:])

    def test_two_notes_and_a_missing_field(self):
        mine = Trip(2, 5, 'mine', 3)
        self.assertEqual(note(mine, 1), "2518")
        self.assertEqual(note(mine, 2), "2529")
        self.assertEqual(note(Trip(2, 5, 'orchard', 8), 1), "2518")
        self.assertEqual(resume("2518"), resume("2529"))
        self.assertEqual(note(Trip(2, 7, 'orchard', 0), 1), "2710")

    def test_swap_can_go_unnoticed(self):
        self.assertNotEqual(resume("2518"), resume("5218"))
        self.assertEqual(resume("5218"), Trip(5, 2, 'pier', 0))

    def test_outside_the_model(self):
        for bad in ["2618", "9997", "0516", "2507", "2 51", "²518", "２５１８", "25188", "251", 2518]:
            with self.assertRaises(ValueError):
                resume(bad)
        for x in [False, 1.0, 0, 6]:
            with self.assertRaises(ValueError):
                note(Trip(x, 1, 'mine', 0), 1)
