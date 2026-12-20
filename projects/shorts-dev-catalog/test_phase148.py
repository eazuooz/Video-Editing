import unittest
from phase148 import Actor, BOTH, plaza, project


class TestPlaza(unittest.TestCase):
    def test_gap_and_shared_object(self):
        a = plaza(True)
        for viewer in ("blue", "gold"):
            self.assertEqual(a[viewer]["spectator"], [False]*3)
            self.assertEqual(a["spectator"][viewer], [False]*3)
            self.assertEqual(a[viewer]["beacon"], [True]*3)
        self.assertEqual(a["blue"]["gold"], [True]*3)

    def test_view_only(self):
        self.assertEqual(plaza(True, view_only=True)["gold"]["spectator"], [False, True, True])

    def test_trigger_remains_on_street(self):
        a = plaza(True)
        self.assertEqual(a["spectator"]["pad"], [True, False, False])
        self.assertEqual(a["gold"]["pad"], [False]*3)
        self.assertEqual(a["gold"]["marker"], [True, False, False])
        self.assertEqual(plaza(False)["gold"]["pad"], [True, False, False])

    def test_no_invalid_match(self):
        with self.assertRaises(ValueError):
            project(Actor("viewer", BOTH), Actor("gate"))
        with self.assertRaises(ValueError):
            project(Actor("viewer"), Actor("gate", 0))
