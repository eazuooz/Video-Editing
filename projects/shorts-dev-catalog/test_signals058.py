import unittest
from signals058 import EARLY, DELAYED, SIGN, read_row, read_sign


class SteeringTests(unittest.TestCase):
    def test_empty_row_at_start(self):
        start = read_row(DELAYED, 0)
        self.assertEqual((start.lane, start.route, start.lamps), (0, (0,), (-1,)*5))

    def test_same_end_different_path(self):
        early = read_row(EARLY, 5)
        late = read_row(DELAYED, 5)
        self.assertEqual(early.route, (0, -1, 0, -1, -2, -3))
        self.assertEqual(late.route, (0, -1, -2, -1, -2, -3))
        self.assertEqual(early.lane, late.lane)
        self.assertEqual(early.lamps, (0, 1, 0, 0, 0))
        self.assertEqual(late.lamps, (0, 0, 1, 0, 0))

    def test_each_picture_keeps_the_history(self):
        for s in (*SIGN, EARLY):
            end = read_row(s, 5)
            for t in range(6):
                b = read_row(s, t)
                self.assertEqual(b.lamps, end.lamps[:t]+(-1,)*(5-t))
                self.assertEqual(b.route, end.route[:t+1])
                self.assertEqual(b.lane, 2*sum(b.lamps[:t])-t)

    def test_sequential_and_parallel(self):
        for parallel, duration in [(False, 25), (True, 5)]:
            for t in range(duration+1):
                grid = read_sign(t, parallel)
                cells = [v for row in grid for v in row]
                self.assertEqual(25-cells.count(-1), t*(5 if parallel else 1))
            self.assertEqual(cells.count(1), 9)
            pattern = [''.join('#' if q else '.' for q in r) for r in grid]
            self.assertEqual(pattern, ['..#..','...#.','#####','...#.','..#..'])
        self.assertEqual(read_sign(25, False), read_sign(5, True))
        self.assertEqual(read_sign(5, False)[0], read_sign(5, True)[0])

    def test_input_domain(self):
        for s,t in [('LLRR',2), ('LLULL',2), (EARLY,6), (EARLY,-1), (EARLY,2.5)]:
            with self.assertRaises(ValueError):
                read_row(s,t)
        for t,p in [(26,False),(6,True),(-1,False)]:
            with self.assertRaises(ValueError):
                read_sign(t,p)


if __name__ == '__main__':
    unittest.main()
