import unittest
import field086 as f


class TestArrows(unittest.TestCase):
    def test_detour(self):
        e = f.experiment()
        self.assertEqual(e['steps'], 15)
        self.assertEqual(e['startPath'][1], (5, 5))
        self.assertEqual(e['nearVisits'], 2)
        self.assertEqual(e['closedVisits'], 54)
        self.assertGreater(e['separateVisits'], e['visited'])

    def test_wall_moved(self):
        y = f.Yard()
        arrows = f.field(y)[1]
        closed = f.Yard(walls=y.walls | {f.GATE})
        with self.assertRaises(ValueError):
            f.follow(closed, arrows, f.START)
        moved = f.Yard(walls=closed.walls-{(6, 7)})
        path = f.follow(moved, f.field(moved)[1], f.START)
        self.assertIn((6, 7), path)
        self.assertEqual(len(path)-1, 7)

    def test_blocked_or_missing(self):
        y = f.Yard()
        with self.assertRaises(ValueError):
            f.field(y, (6, 5))
        with self.assertRaises(ValueError):
            f.follow(y, {}, (4, 3))
        with self.assertRaises(ValueError):
            f.follow(y, {(4,3):(4,4),(4,4):(4,3)}, (4,3))

    def test_ties_and_origin(self):
        y = f.Yard()
        d, edges, _ = f.field(y)
        self.assertNotIn(f.GOAL, edges)
        self.assertEqual(f.follow(y, edges, f.GOAL), [f.GOAL])
        for p in [(9, 5), (9, 7), (11, 5), (11, 7)]:
            self.assertEqual(d[p], 2)
            self.assertEqual(d[edges[p]], 1)
