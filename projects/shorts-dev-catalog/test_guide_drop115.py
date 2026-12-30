"""Synthetic 115 preview checks. No captures, media reads or file writes."""
import unittest
from unittest.mock import patch

from PIL import Image

import drop115 as drop
import guide_drop115 as guide
import score115 as score


def sample(row):
    return dict(frame=0, pose=row, boards=drop.expected(row))


def pair(row):
    state = score.expected(row)
    return [dict(frame=0, panel=j, id=row['id'], tick=row['tick'], view=row['view'],
                 boards=[{**state, **score.anchors(row, state, j)}]) for j in (0, 1)]


class Preview(unittest.TestCase):
    def setUp(self):
        self.rgb = Image.new('RGB', (1080, 1080), 'red')
        self.rgb.paste('green', (0, 540, 540, 1080))
        self.rgb.paste('blue', (540, 540, 1080, 1080))

    def test_native_views_untouched_and_gutters_highlight_the_closeup(self):
        before = self.rgb.tobytes()
        for cue in drop.CUES:
            row = drop.pose(cue, 60)
            for lang in ('ko', 'en'):
                with patch.object(guide, 'text', wraps=guide.text) as draw:
                    tile = guide.panel(self.rgb, row, sample(row), lang, frame=0)
                self.assertEqual(tile.size, (984, 984))
                header, left, right = [c.args[1:] for c in draw.call_args_list]
                labels = drop.captions(row, lang)
                self.assertEqual(header, (492, 29, labels[0], 39, guide.GOLD, 860))
                water = cue in (13, 15)
                self.assertEqual(left, (282, 522, labels[1], 38, guide.PAPER if water else guide.MINT, 395))
                self.assertEqual(right, (702, 522, labels[2], 38, guide.MINT if water else guide.PAPER, 395))
                for y, target in ((0, 60), (540, 552)):
                    expected = self.rgb.crop((0, y, 1080, y+540)).resize((864, 432), Image.Resampling.LANCZOS)
                    self.assertEqual(tile.crop((60, target, 924, target+432)).tobytes(), expected.tobytes())
        self.assertEqual(self.rgb.tobytes(), before)

    def test_phone_scale_and_label_fit(self):
        for row in drop.pilot():
            for lang in ('ko', 'en'):
                for label, size, limit in zip(drop.captions(row, lang), (39, 38, 38), (860, 395, 395)):
                    a, b, c, d = guide.original.font(size).getbbox(label)
                    self.assertLessEqual(c-a, limit)
                    self.assertLessEqual(d-b, 56)
        row = drop.pose(15, 60)
        self.assertEqual(drop.captions(row, 'en')[1:], ('Sand   3 on floor', 'Water   4 on floor'))
        phone = guide.phone(guide.panel(self.rgb, row, sample(row)))
        self.assertEqual(phone.size, (375, 375))
        for point, color in [((188, 100), (255, 0, 0)), ((110, 280), (0, 128, 0)), ((260, 280), (0, 0, 255))]:
            self.assertEqual(phone.getpixel(point), color)
        self.assertEqual(phone.getpixel((32, 100)), phone.getpixel((342, 100)))
        self.assertNotEqual(phone.getpixel((32, 100)), (255, 0, 0))
        self.assertEqual(phone.getpixel((40, 100)), (255, 0, 0))

    def test_shared_ids_use_native_view_not_cue_number(self):
        old, new = score.pose(12, 0), drop.pose(12, 0)
        trace = pair(old)
        self.assertEqual(guide.panel(self.rgb, old, trace, 'en', frame=0).tobytes(),
                         guide.original.panel(self.rgb, old, trace, 'en').tobytes())
        for row, bad in ((old, sample(new)), (new, trace)):
            with self.assertRaises(ValueError):
                guide.panel(self.rgb, row, bad)
        for row, trace in ((old, trace), (new, sample(new))):
            with self.assertRaises(ValueError):
                guide.panel(self.rgb, row, trace, frame=1)

    def test_mismatched_trace_or_layout_is_rejected(self):
        row = drop.pose(15, 60)
        bad = sample(row)
        bad['boards'][1]['floorCount'] = 4
        with self.assertRaises(ValueError):
            guide.panel(self.rgb, row, bad)
        with self.assertRaises(ValueError):
            guide.panel(self.rgb, row, sample(drop.pose(14, 60)))
        with self.assertRaises(ValueError):
            guide.panel(self.rgb, row, sample(row), 'fr')
        with self.assertRaises(ValueError):
            guide.panel(self.rgb.convert('L'), row, sample(row))
        with self.assertRaises(ValueError):
            guide.phone(self.rgb)


if __name__ == '__main__':
    unittest.main()
