"""Check captions and make small in-memory mark tests without production images."""
from decimal import Decimal
import re
import unittest

from PIL import Image

import guide100 as base
import teach100 as teach
from score100 import VIEWS, pose


class TeachingPanels(unittest.TestCase):
    def test_labels_fit_and_other_views_stay_identical(self):
        captions = set()
        for i, view in VIEWS.items():
            for tick in range(61):
                row = pose(i, tick)
                labels = teach.labels(row)
                captions.add(labels)
                if view not in (3, 10, 11, 17, 18, 19, 23, 24, 39):
                    self.assertEqual(labels, base.labels(row))
        for pair in captions:
            for text, limit in zip(pair, (676, 864), strict=True):
                l, t, r, b = base.font(35).getbbox(text)
                self.assertLessEqual(r-l, limit, text)
                self.assertLessEqual(b-t, 51, text)

    def test_every_displayed_product(self):
        for i in (30, 31, 32, 33, 34):
            for tick in range(61):
                row = pose(i, tick)
                top, bottom = teach.labels(row)
                count = Decimal(re.search(r'([\d.]+)바퀴', top)[1])
                lengths = [Decimal(x) for x in re.findall(r'([\d.]+) m', bottom)]
                self.assertEqual(2*count, lengths[0], (i, tick))
                self.assertLess(abs(float(lengths[0])-row['rolling']), .01)
                if i in (33, 34):
                    self.assertLess(abs(float(lengths[1])-row['travel']), .005)
                if i == 34:
                    self.assertEqual(lengths, [12, 10, 2])
        for i, tick, turns, length in ((30, 15, '0.25', '0.5'), (31, 15, '2.25', '4.5'),
                                       (31, 45, '4.75', '9.5'), (32, 60, '6', '12')):
            a, b = teach.labels(pose(i, tick))
            self.assertIn(turns+'바퀴', a)
            self.assertIn(length+' m', b)

    def test_single_peak_only(self):
        peak = []
        for i in (40, 41, 42, 43):
            for tick in range(61):
                sample = pose(i, tick)
                top, bottom = teach.labels(sample)
                self.assertEqual('100%' in bottom, sample['lateral'] == 1)
                self.assertEqual(top.split()[-1] == '8°', '100%' in bottom)
                if '100%' in bottom:
                    peak.append((i, tick))
                if '초과' in bottom:
                    self.assertTrue(.999 < sample['lateral'] < 1)
        self.assertEqual(peak, [(41, 60), (42, 0)])
        self.assertIn('7.98°', teach.labels(pose(41, 59))[0])
        self.assertIn('60%', teach.labels(pose(43, 60))[1])

    def test_ray_stops_at_road_when_uncovered(self):
        self.assertNotIn('닿', teach.labels(pose(5, 30))[1])
        self.assertNotIn('닿', teach.labels(pose(6, 41))[1])
        self.assertIn('닿', teach.labels(pose(6, 42))[1])
        tips = [teach.contact(pose(6, t))[1][1] for t in range(61)]
        self.assertEqual(tips, sorted(tips))
        self.assertEqual(tips[42:], [877]*19)
        original = Image.new('RGB', (1080, 1080), '#192d3f')
        for t, visible in ((0, False), (30, False), (42, True), (60, True)):
            canvas = teach.panel(original, 6, t)
            self.assertEqual(canvas.getpixel((673, 877)) == (255, 206, 86), visible)

    def test_roll_speed_and_damping(self):
        for i, expected in ((19, 44.01), (22, .025)):
            row = pose(i, 60)
            self.assertAlmostEqual(teach.bank_speed(row), expected, delta=.003)
            self.assertIn('변화 속도', teach.labels(row)[1])
        self.assertIn('44°/초', teach.labels(pose(19, 60))[1])
        self.assertIn('0.03°/초', teach.labels(pose(22, 60))[1])
        for t in range(61):
            row = pose(20, t)
            self.assertEqual(row['damper'][1], 0)
            self.assertNotIn('빨간', ''.join(teach.labels(row)))
        for t in range(1, 23):
            row = pose(21, t)
            top, note = teach.labels(row)
            self.assertLess(row['up'][1]*row['damper'][1], 0)
            self.assertIn('빨간', top)
            self.assertIn('아래로' if row['up'][1]>0 else '위로', note)
        self.assertIn('아래로', teach.labels(pose(21, 5))[1])
        self.assertIn('위로', teach.labels(pose(21, 15))[1])

    def test_legend_matches_contact_and_leaves_roof_alone(self):
        raw = Image.new('RGB', (1080, 1080), '#253c51')
        for i, tick in ((67, 0), (67, 59), (67, 60), (68, 0), (68, 60)):
            view = teach.panel(raw, i, tick)
            self.assertEqual(view.size, (984, 984))
            self.assertEqual(view.getpixel((212, 224)) == (255, 206, 86),
                             pose(i, tick)['road'][1] > 0)
            self.assertEqual(view.getpixel((492, 220)), raw.getpixel((0, 0)))
            self.assertEqual(view.getpixel((492, 699)), raw.getpixel((0, 0)))
        self.assertIn('1.7°', teach.labels(pose(68, 60))[1])
        self.assertEqual(raw.getextrema(), ((37, 37), (60, 60), (81, 81)))

    def test_passthrough_and_input_validation(self):
        raw = Image.new('RGB', (1080, 1080), '#253c51')
        for i in (2, 7, 15, 25, 29, 39, 52, 69):
            self.assertEqual(teach.panel(raw, i, 15).tobytes(), base.panel(raw, i, 15).tobytes())
        for i, tick in ((1, 0), (6, -1), (20, 61)):
            with self.assertRaises(ValueError):
                teach.panel(raw, i, tick)
        with self.assertRaises(ValueError):
            teach.panel(Image.new('RGB', (100, 100)), 5, 0)


if __name__ == '__main__':
    unittest.main()
