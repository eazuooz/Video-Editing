import unittest
import rooms051 as rooms


class DungeonTests(unittest.TestCase):
    def test_paired_doors_need_not_connect(self):
        layout = rooms.broken()
        self.assertTrue(rooms.seams_match(layout))
        self.assertEqual(rooms.reachable(layout), ([0, 1, 5, 6], []))
        rooms.connect(layout, 6, 10)
        self.assertEqual(rooms.reachable(layout)[1], [0, 1, 5, 6, 10, 14, 15])

    def test_unpaired_or_exterior_door(self):
        bad = rooms.broken()
        bad[5] ^= rooms.NORTH
        self.assertFalse(rooms.seams_match(bad))
        with self.assertRaises(ValueError):
            rooms.reachable(bad)
        with self.assertRaises(ValueError):
            rooms.connect(bad, 3, 4)
        bad = rooms.broken()
        bad[0] |= rooms.NORTH
        self.assertFalse(rooms.seams_match(bad))

    def test_choices_and_backtracking(self):
        self.assertEqual(rooms.candidates([5, 6, 3], rooms.WEST, rooms.SOUTH), [6])
        self.assertEqual(rooms.backtrack_demo(), [dict(atOne=6, below=[]), dict(atOne=5, below=[0])])

    def test_thousand_decorated_floors(self):
        for seed in range(1000):
            floor = rooms.generate(seed)
            self.assertEqual(floor, rooms.generate(seed))
            path = rooms.tile_path(rooms.walkable(floor))
            traversed = []
            for x, y in path:
                index = x // 5 + 4 * (y // 5)
                if not traversed or traversed[-1] != index:
                    traversed.append(index)
            self.assertEqual(traversed, floor['path'])
            self.assertTrue(all(x not in floor['path'] for x in floor['rewards']))

    def test_late_obstruction_can_cut_the_route(self):
        floor = rooms.generate(0)
        tiles = rooms.walkable(floor)
        path = rooms.tile_path(tiles)
        tiles.remove(path[2])
        self.assertFalse(rooms.tile_path(tiles))
