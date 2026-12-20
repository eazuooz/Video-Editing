"""Check the pose guide on sampled metadata and a handful of existing images."""
import unittest
from math import floor

from PIL import Image, ImageColor
from series import W, sha
from score103 import pose, pilot
import guide103 as guide


class SkyGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = guide.checked_pilot()

    def test_pilot_labels_fit_both_strips(self):
        rows = list(pilot())
        self.assertEqual(len(rows), 193)
        self.assertEqual({r['pose']['view'] for r in self.records}, set(range(1,9)))
        for row in rows:
            for text,size,limit in zip(guide.labels(row), (35,36), (650,860)):
                l,t,r,b = guide.font(size).getbbox(text)
                self.assertLessEqual(r-l, limit, text)
                self.assertLessEqual(b-t, 50, text)
            for shape,x,y in guide.markers(row):
                self.assertTrue(24 < x < 1056 and 24 < y % 540 < 516)
                if shape == 'circle':
                    self.assertIn((x,y), ((540.5,164.5), (540.5,704.5)))
                if shape == 'diamond':
                    self.assertEqual((x,y), (540.5,444.5))

    def test_directions_and_frozen_control(self):
        def marks(i):
            return [m[0] for m in guide.markers(pose(i,30))]
        self.assertEqual(marks(4), ['circle','diamond'])
        self.assertEqual(marks(9), ['circle'])
        self.assertEqual(marks(15), ['circle'])
        self.assertIn('diamond', marks(16))
        self.assertEqual(marks(27), ['diamond'])
        self.assertIn('ground', marks(33))
        self.assertIn('tangent', marks(38))
        self.assertEqual(marks(41), ['circle','circle'])
        self.assertEqual(marks(48), ['circle'])
        self.assertEqual(marks(53), ['circle','diamond'])
        self.assertIn('24 km', guide.labels(pose(43,60))[0])
        self.assertIn('2 km', guide.labels(pose(43,60))[1])
        self.assertIn('75 km', guide.labels(pose(50,60))[0])
        self.assertIn('0 km', guide.labels(pose(50,60))[1])

    def test_counts_follow_all_accumulation_steps(self):
        sums = set()
        for r in pilot():
            if 27 <= r['id'] <= 31:
                self.assertIn(f"{r['count']} / 32", guide.labels(r)[1])
                sums.add(r['count'])
        self.assertEqual(sums, set(range(33)))

    def test_horizon_tracks_the_lower_tangent(self):
        rows = [pose(i,t) for i in range(32,39) for t in (0,15,30,45,60)]
        ys = [guide.markers(r)[-1][2] for r in rows]
        self.assertAlmostEqual(ys[0], guide.sky_for(rows[0])['pixelC'][1])
        self.assertAlmostEqual(ys[-1], guide.sky_for(rows[-1])['upperTangent'][1])
        self.assertTrue(all(b <= a+0.05 for a,b in zip(ys,ys[1:])))
        self.assertGreater(min(ys), 444.5+24)

    def test_markers_leave_measured_pixels_visible(self):
        for idx in (13, 85, 128, 145, 178):
            rec = self.records[idx]
            row = rec['pose']
            path = W/guide.STEM/f'{idx:05}.png'
            self.assertEqual(sha(path), rec['sha256'])
            with Image.open(path) as src:
                marked = guide.annotate(src, row['id'], row['tick'])
                for u,v,color,_,_ in rec['checks']:
                    self.assertEqual(marked.getpixel((u,v)), tuple(color))
                for shape,x,y in guide.markers(row):
                    if shape not in ('circle','diamond'):
                        continue
                    color = guide.WHITE if shape == 'circle' else guide.GOLD
                    self.assertEqual(marked.getpixel((floor(x),floor(y)-18)), ImageColor.getrgb(color))
                if idx == 13:
                    self.assertNotEqual(src.getpixel((540,146))[:3], marked.getpixel((540,146)))
                    self.assertEqual(guide.panel(src, row['id'], row['tick']).size, (984,984))

    def test_sheet_and_invalid_inputs(self):
        self.assertEqual(guide.contact_sheet((13,)).size, (1125,376))
        for indices in ((), (193,), (-1,), (True,), tuple(range(13))):
            with self.assertRaises(ValueError):
                guide.contact_sheet(indices)
        with self.assertRaises(ValueError):
            guide.labels(dict(pose(9, 30), height=2.))
        with self.assertRaises(ValueError):
            guide.annotate(Image.new('RGB',(32,32)), 9,30)


if __name__ == '__main__':
    unittest.main()
