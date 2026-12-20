"""CPU checks of the two projected panels. No engine or media access."""
import json
from math import cos, degrees, dist, floor, hypot, radians
from pathlib import Path
import unittest

from scatter103 import SKY, pixel, rgb8
from section103 import section, _advance, _marker


def pairs(coords):
    return zip(coords[::2], coords[1::2], strict=True)


class SectionTest(unittest.TestCase):
    def test_theoretical_marks_and_actual_pixel(self):
        record = Path(__file__).with_name('trials')/'103-story-study.json'
        study = json.loads(record.read_text(encoding='utf-8'))['projection']
        s = section(75)
        for item in study['rays']:
            key = item['id']
            self.assertEqual(s['deg'+key], item['deg'])
            for actual, expected in zip(s['upper'+key], item['upperXY'], strict=True):
                self.assertAlmostEqual(actual, expected, delta=.00051)
            i, j = map(floor, item['upperXY'])
            self.assertEqual(s['pixel'+key], [i+.5, j+.5])
            ray = pixel(75, i, j)
            self.assertEqual(s['hit'+key], ray.ground)
            self.assertEqual(s['linear'+key], list(ray.scattered))
            self.assertEqual(s['rgb'+key], list(rgb8(ray.scattered)))
            self.assertEqual(s['column'+key], ray.column)
        self.assertEqual(s['pixelB'], [540.5, 444.5])
        self.assertNotEqual(s['degB'], s['pixelDegB'])
        self.assertEqual(s['rgb'], [97, 141, 187])
        self.assertNotEqual(s['rgb'], [98, 142, 188])  # Ideal -24 degree ray.
        self.assertEqual(s['rgbA'], [0, 0, 0])
        self.assertTrue(s['hitC'])
        self.assertFalse(s['hitB'])
        for key, field in [('camera', 'lowerCameraXY'), ('tangent', 'lowerTangentXY'),
                           ('upperTangent', 'upperTangentXY')]:
            for got, want in zip(s[key], study[field], strict=True):
                self.assertAlmostEqual(got, want, delta=.0051)

    def test_prefix_keeps_the_full_integration_grid(self):
        reference = pixel(75, 540, 444)
        complete = section(75)
        self.assertEqual(len(complete['pointsB']), 64)
        for n in range(33):
            s = section(75, n)
            self.assertEqual(s['count'], n)
            self.assertEqual(s['shown'], n)
            self.assertEqual(s['pointsB'], complete['pointsB'])
            self.assertEqual(s['rgbB'], complete['rgbB'])
            acc = reference.samples[n-1].accumulated if n else (0., 0., 0.)
            self.assertEqual(s['swatch'], list(acc))
            self.assertEqual(s['rgb'], list(rgb8(acc)))
            for key in ('sunArrows', 'eyeArrows'):
                self.assertEqual(len(s[key]), 4*n)
                self.assertEqual(s[key], complete[key][:4*n])
        self.assertEqual([section(75, n)['rgb'] for n in (0, 8, 16, 24, 32)],
                         [[0, 0, 0], [13, 26, 44], [71, 107, 150],
                          [96, 139, 185], [97, 141, 187]])

    def test_sun_to_sample_and_sample_to_eye(self):
        for h in (2., 56., 57., 75.):
            s = section(h)
            ray = pixel(h, 540, 444)
            for k, (x, y) in enumerate(pairs(s['pointsB'])):
                step = ray.samples[k]
                self.assertAlmostEqual(dist((x,y), s['camera'])/1.35, step.distance)
                self.assertAlmostEqual(hypot(x-146, y-1024)/1.35-600, step.height)
                ix, iy, jx, jy = s['sunArrows'][4*k:4*k+4]
                self.assertEqual((jx, jy), (x, y))
                self.assertGreater(ix, x)
                self.assertLess(iy, y)
                self.assertAlmostEqual((ix-x)/(y-iy), .6/.8, delta=1e-6)
                ax, ay, bx, by = s['eyeArrows'][4*k:4*k+4]
                self.assertEqual((ax, ay), (x, y))
                self.assertLess(bx, ax)
                self.assertAlmostEqual(dist((x,y), (bx,by)) + dist((bx,by), s['camera']),
                                       dist((x,y), s['camera']))

    def test_shell_ground_and_clipped_guides(self):
        self.assertEqual(_advance([10, 10], (-1., 0.), 100), [0, 10])
        self.assertEqual(_advance([1070, 440], (1., 2.), 100), [1080, 460])
        self.assertEqual(_advance([0, 500], (0., 1.), 100), [0, 540])
        self.assertEqual(_advance([30, 20], (1., -1.), 100), [50, 0])
        self.assertEqual(_marker(500, 541), [])
        self.assertEqual(section(70)['pointsA'], [])
        self.assertEqual(section(75)['lineA'][:6], section(75)['camera']*3)
        for h in (2, 24, 48, 56, 57, 69.9, 70, 70.1, 75):
            s = section(h)
            for key in 'ABC':
                origin, near, far, tip = pairs(s['line'+key])
                self.assertEqual(list(origin), s['camera'])
                self.assertAlmostEqual(dist(near, far)/1.35, s['gasKm'+key])
                points = list(pairs(s['points'+key]))
                if points:
                    self.assertEqual(len(points), 32)
                    self.assertAlmostEqual(dist(near, points[0]), dist(near, far)/64)
                    self.assertAlmostEqual(dist(far, points[-1]), dist(near, far)/64)
                    radius = 600 if s['hit'+key] else 670
                    self.assertAlmostEqual(dist(far, (146, 1024)), 1.35*radius)
                if s['hit'+key]:
                    self.assertEqual(far, tip)
                if h <= 70:
                    self.assertEqual(near, origin)
                elif points:
                    self.assertGreater(dist(origin, near), 0)
                anchor = s['anchor'+key]
                self.assertAlmostEqual(dist(origin, anchor)+dist(anchor, tip), dist(origin, tip))
        self.assertTrue(section(56)['hitB'])
        self.assertFalse(section(57)['hitB'])

    def test_tangency_and_curves(self):
        for h in (2., 12., 24., 40., 48., 62.25, 75.):
            s = section(h)
            self.assertEqual(s['lineTangent'], s['camera']+s['tangent'])
            self.assertAlmostEqual(s['dip'], degrees(SKY.dip(h)))
            cx, cy = s['camera']
            x, y = s['tangent']
            self.assertAlmostEqual((x-cx)*(x-146)+(y-cy)*(y-1024), 0)
            for key, radius in [('ground', 600), ('outer', 670)]:
                for x, y in pairs(s[key]):
                    self.assertAlmostEqual(hypot(x-146, y-1024), 1.35*radius)
                self.assertAlmostEqual(s[key][-1], 540)
            horizon = list(pairs(s['horizon']))
            self.assertIn(tuple(s['upperTangent']), horizon)
            self.assertAlmostEqual(horizon[0][0]+horizon[-1][0], 1080)
            self.assertAlmostEqual(horizon[0][1], horizon[-1][1])
            if h >= 48:
                self.assertGreater(horizon[0][0], 0)
                self.assertAlmostEqual(horizon[-1][1], 540)
                self.assertLess(horizon[-2][1], 540)
            for x, y in horizon:
                ndc = SKY.horizon(h, x/540-1, radians(108))
                if ndc is None:
                    self.assertAlmostEqual(y, 540)
                else:
                    self.assertAlmostEqual(y, 270*(1-ndc))

    def test_flat_json_and_bounds_through_ascent(self):
        for h in range(2, 76):
            s = section(h)
            self.assertEqual(json.loads(json.dumps(s, allow_nan=False)), s)
            for key, vals in s.items():
                if not isinstance(vals, list):
                    self.assertIn(type(vals), (int, float, bool))
                    continue
                self.assertTrue(all(type(v) in (float, int) for v in vals))
                if key.startswith(('rgb', 'linear', 'swatch')):
                    self.assertEqual(len(vals), 3)
                    continue
                for x, y in pairs(vals):
                    self.assertTrue(0 <= x <= 1080 and 0 <= y <= 540, (h, key, x, y))
        self.assertEqual(section(75), section(75., 32))
        # An analytical tangent for the sampled B pixel, between integer heights.
        h = 600/cos(radians(section(75)['pixelDegB']))-600
        self.assertTrue(section(h-1e-7)['hitB'])
        self.assertFalse(section(h+1e-7)['hitB'])

    def test_bad_input(self):
        for x in [1.999, 75.01, None, False, '75', float('inf'), float('nan')]:
            with self.assertRaises(ValueError):
                section(x)
        for n in [-1, 33, 1.5, 8., True, '32', None]:
            with self.assertRaises(ValueError):
                section(75, n)


if __name__ == '__main__':
    unittest.main()
