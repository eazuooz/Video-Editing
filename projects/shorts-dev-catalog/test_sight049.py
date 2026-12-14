import unittest
from sight049 import BLUE, RED, MARKERS, POST, observe, wall_hit, columns, ceiling, fill


class MarkerTests(unittest.TestCase):
    def test_switch_without_moving_the_markers(self):
        close, front, hits, seen = observe((0,0))
        self.assertEqual([len(x) for x in (MARKERS,close,front,seen)], [8,5,2,1])
        self.assertEqual(front, [RED,BLUE])
        self.assertEqual(hits, [(0,2),BLUE])
        self.assertEqual(seen, [BLUE])
        self.assertEqual(observe((2.25,0))[-1], [RED])
        self.assertEqual(observe((0,0),walls=())[-1], [RED,BLUE])

    def test_nearest_hit_and_limits(self):
        self.assertEqual(wall_hit((0,0), RED, [(-1,1,4),POST,(-1,1,1)]), (0,1))
        self.assertEqual(wall_hit((0,0), RED, [(-1,1,-1),(-1,1,4)]), RED)
        self.assertEqual(wall_hit((0,0), (1.3,4), [POST]), (.65,2))
        self.assertEqual(observe((0,0), [(0,0),(0,9),(1,1),(1,.9)])[1], [(0,9),(1,1)])

    def test_hidden_tick_breaks_run(self):
        value = 0
        for _ in range(59):
            value = fill(value, True)
        self.assertEqual(value, 59)
        self.assertEqual(fill(value, False), 0)
        self.assertEqual(fill(fill(value, True), True), 60)

    def test_wall_projection(self):
        rows = list(columns())
        self.assertTrue(all(height == .5 for _,height,_ in rows))
        self.assertEqual(rows[8][2], .5)
        self.assertAlmostEqual(rows[0][2], .35355339)
        near = list(columns(walls=((-5,5,4), POST)))
        self.assertEqual(near[8][1], 1)
        self.assertEqual(near[0], rows[0])
        self.assertIsNone(list(columns(walls=()))[8])

    def test_same_middle_height_different_surface(self):
        self.assertEqual(ceiling([(1,3)]*3), 0)
        self.assertAlmostEqual(ceiling([(1,2.88),(1,3),(1,3.12)]), 11.30993, places=4)
        self.assertIsNone(ceiling([(1,3),(1,3),(2,3.2)]))
        self.assertIsNone(ceiling([(1,2.8),(1,3),(1,2.8)]))
        self.assertIsNone(ceiling([(1,3),(1,3),(None,None)]))
