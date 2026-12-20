"""CPU-only checks for the two inset labels and teaching-panel passthrough."""
import unittest

from PIL import Image, ImageChops, ImageDraw

import assist100 as assist
import guide100 as guide
from score100 import pose
import teach100


class AssistPanels(unittest.TestCase):
    def test_equal_moment_at_all_244_poses(self):
        for i in (45, 46, 47, 48):
            for tick in range(61):
                row = pose(i, tick)
                expected = 1 if i <= 46 else 3 if i == 48 else 1+tick/30
                ratio = assist.coefficient(i, tick)
                self.assertAlmostEqual(ratio, expected)
                self.assertAlmostEqual(row['bank'], ratio*row['assistBank'])
                top, bottom = assist.labels(i, tick)
                self.assertEqual(top, '×1')
                self.assertEqual(bottom[0], '×')
                self.assertAlmostEqual(float(bottom[1:]), expected, delta=.005)
                self.assertEqual(bottom == '×1', expected == 1)
                self.assertEqual(bottom == '×3', expected == 3)
        self.assertEqual(assist.labels(47, 39), ('×1', '×2.3'))

    def test_fit_at_phone_scale(self):
        values = {assist.labels(47, tick)[1] for tick in range(61)}
        self.assertEqual(len(values), 61)
        for size, lines in ((36, ['같은 외력']), (35, ['복원 계수']), (49, values)):
            for line in lines:
                l, t, r, b = guide.font(size).getbbox(line)
                self.assertLessEqual(r-l, 210, line)
                self.assertLessEqual(b-t, 51, line)
                self.assertGreaterEqual((b-t)*375/1080, 10, line)

    def test_both_old_arrows_fully_replaced_including_edges(self):
        # Give the former blue/mint arrows a margin over the measured
        # x=666..702, y=181..322 extents in both camera panels.
        blank = Image.new('RGB', (984, 984), '#203747')
        marked = blank.copy()
        draw = ImageDraw.Draw(marked)
        for offset in (0, 492):
            draw.rectangle((661, 175+offset, 708, 326+offset), fill='red')
        for i, tick in ((45, 0), (46, 60), (47, 39), (48, 60)):
            result = assist.mark(marked.copy(), i, tick)
            expected = assist.mark(blank.copy(), i, tick)
            self.assertIsNone(ImageChops.difference(result, expected).getbbox())

    def test_cars_roofs_titles_and_camera_input_unchanged(self):
        raw = Image.new('RGB', (1080, 1080), '#253c51')
        for i, tick in ((45, 45), (46, 40), (47, 39), (48, 60)):
            before = teach100.panel(raw, i, tick)
            after = assist.panel(raw, i, tick)
            self.assertEqual(after.size, (984, 984))
            diff = ImageChops.difference(before, after)
            for offset in (0, 492):
                bounds = (638, 144+offset, 878, 348+offset)
                self.assertIsNotNone(diff.crop(bounds).getbbox())
                ImageDraw.Draw(diff).rectangle(bounds, fill='black')
            self.assertIsNone(diff.getbbox())
        self.assertEqual(raw.getextrema(), ((37, 37), (60, 60), (81, 81)))

    def test_passthrough_and_validation(self):
        raw = Image.new('RGB', (1080, 1080), '#253c51')
        for i in (6, 18, 20, 31, 41, 49, 67):
            diff = ImageChops.difference(assist.panel(raw, i, 15), teach100.panel(raw, i, 15))
            self.assertIsNone(diff.getbbox())
        for i, tick in ((1, 0), (45, -1), (46, 61), (49, 15)):
            with self.assertRaises(ValueError):
                assist.coefficient(i, tick)
        with self.assertRaises(ValueError):
            assist.mark(raw, 45, 0)
        with self.assertRaises(ValueError):
            assist.panel(Image.new('RGB', (100, 100)), 47, 30)


if __name__ == '__main__':
    unittest.main()
