import unittest
from ink118 import WHITE, INK, kite, packet, paint, report, snapshot


class WhiteboardTests(unittest.TestCase):
    def test_pen_data(self):
        self.assertEqual([len(kite(i)) for i in (5, 20, 60)], [30, 120, 360])
        self.assertEqual(len(WHITE), 65536)
        self.assertEqual(report()['sampleDiff'], [(11, 10), (11, 11)])
        self.assertEqual(packet(0, 0), bytes((0, 0, *INK, 3)))

    def test_clipping(self):
        data, point = paint(packet(127, 127))
        self.assertEqual(point, (127, 127))
        self.assertEqual(sum(v != 255 for v in data[::4]), 4)
        self.assertEqual(len(data), len(WHITE))
        self.assertEqual(data[:4], WHITE[:4])

    def test_late_joiner(self):
        samples = kite(20)
        cache = {}
        complete, _ = paint(samples)
        self.assertEqual(complete, paint(samples)[0])
        for n in (1, 12, 20):
            a, cold = snapshot(samples, n, cache)
            b, warm = snapshot(samples, n, cache)
            self.assertEqual(a, complete)
            self.assertEqual(a, b)
            self.assertEqual((cold['imageBytes'], warm['imageBytes']), (65536, 0))
            self.assertEqual(warm['laterBytes'], (20 - n) * 6)
            cache[cold['content']] = WHITE
            c, updated = snapshot(samples, n, cache)
            self.assertFalse(updated['cacheHit'])
            self.assertEqual(c, complete)

    def test_broken_line_if_cursor_missing(self):
        stroke = kite(20)
        a, cursor = paint(stroke[:72])
        self.assertNotEqual(paint(stroke[72:], a)[0], paint(stroke[72:], a, cursor)[0])

    def test_bad_points_and_truncation(self):
        for buf in (kite(20)[:-1], bytes([129, 0, 1, 2, 3, 3]), bytes(6)):
            with self.assertRaises(ValueError):
                paint(buf)
        with self.assertRaises(ValueError):
            snapshot(kite(20), 21, {})
