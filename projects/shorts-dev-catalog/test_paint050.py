import unittest
from paint050 import HAND, Shelf, compare, paint, tile


class PaintTest(unittest.TestCase):
    def test_move_wall_does_not_move_paint_mark_in_world(self):
        near, far = compare(1), compare(2)
        self.assertEqual((near['shift'], far['shift']), (108, 54))
        for sample in (near, far):
            self.assertEqual(sample['gap'], .2)
            self.assertEqual(sample['eyeTile'], (0, 0))
            self.assertEqual(sample['parallelTile'], (1, -1))

    def test_left_and_right_are_not_mirrored(self):
        self.assertEqual(compare(1, (-.20, -.4, 0))['shift'], -108)
        self.assertEqual(compare(1, (0., 0., 0.))['parallelTile'], (0, 0))
        self.assertEqual([tile((x, 0, 1))[0] for x in (-.101,-.100,.099,.100)], [-1,0,0,1])

    def test_visible_is_not_reachable(self):
        self.assertEqual(paint(1)['painted'], (0,0))
        blocked = paint(1, Shelf())
        self.assertEqual(blocked['preview'], (0,0))
        self.assertEqual(blocked['status'], 'shelf')
        self.assertIsNone(blocked['painted'])
        self.assertIsNone(paint(1, Shelf(top=.05))['preview'])
        self.assertEqual(paint(1, Shelf(), (.2,-.1,0.))['painted'], (0,0))
        self.assertEqual(paint(1, Shelf(front=1.1))['painted'], (0,0))

    def test_actual_handle_length_matters(self):
        self.assertEqual(paint(2)['status'], 'too_far')
        self.assertIsNone(paint(2)['painted'])
        d = paint(1)['travel']
        self.assertAlmostEqual(d, 1.095445115)
        self.assertEqual(paint(1, reach=d)['painted'], (0,0))
        self.assertIsNone(paint(1, reach=d-.0001)['painted'])
        with self.assertRaises(ValueError):
            paint(0)

if __name__ == '__main__':
    unittest.main()
