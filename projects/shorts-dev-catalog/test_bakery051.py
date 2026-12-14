import unittest
import bakery051 as bakery


class DeliveryTests(unittest.TestCase):
    def test_door_or_corner(self):
        self.assertNotIn(bakery.FINISH, bakery.flood(bakery.room_tiles(True)))
        self.assertEqual(bakery.flood(bakery.room_tiles(False))[bakery.FINISH], 50)

    def test_key_must_be_reachable_before_door(self):
        rooms = bakery.room_tiles(False)
        self.assertFalse(bakery.deliver(rooms, bakery.UNREACHABLE_KEY))
        self.assertFalse(bakery.deliver(bakery.room_tiles(True), bakery.SIDE_KEY))
        plan = bakery.deliver(rooms, bakery.SIDE_KEY)
        self.assertEqual(plan[0], (bakery.ENTRY, False))
        self.assertEqual(plan[-1], (bakery.FINISH, True))
        self.assertIn((bakery.LOCK, True), plan)
        self.assertNotIn((bakery.LOCK, False), plan)
        for ((x,y),had), (p,now) in zip(plan, plan[1:]):
            self.assertEqual(abs(x-p[0])+abs(y-p[1]), 1)
            self.assertIn(p, rooms)
            self.assertEqual(now, had or p == bakery.SIDE_KEY)
        for has_key in (False, True):
            self.assertIn(((2, 10),has_key), plan)

    def test_impossible_or_misplaced_socket(self):
        for key in (bakery.LOCK, bakery.CORNER, (0,0)):
            with self.assertRaises(ValueError):
                bakery.deliver(bakery.room_tiles(False), key)

    def test_all_positions_against_before_door_reachability(self):
        tiles = bakery.room_tiles(False)
        before = bakery.flood(tiles - {bakery.LOCK})
        for key in tiles - {bakery.LOCK}:
            self.assertEqual(bool(bakery.deliver(tiles, key)), key in before)
