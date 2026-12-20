"""Regression checks for the single-scattering reference. No rendered frames needed."""
import json
import unittest
from math import cos, exp, pi, radians, sin, tan
from pathlib import Path

from scatter103 import (BETA, BLACK, HEIGHT, SKY, VIEW_STEPS, WIDTH, march,
                        panel_ray, pixel, rgb8)


class ScatterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        study = Path(__file__).with_name('trials')/'103-story-study.json'
        cls.camera = json.loads(study.read_text(encoding='utf-8'))['projection']

    def test_story_rays_and_columns(self):
        c = self.camera
        self.assertEqual(c['panelPixels'], [WIDTH, HEIGHT])
        self.assertEqual(c['pitchDeg'], 0)
        self.assertEqual((SKY.radius, SKY.thickness, SKY.scale),
                         (c['radiusKm'], c['thicknessKm'], c['densityScaleKm']))
        for ref in c['rays']:
            e = radians(ref['deg'])
            y = HEIGHT/2*(1-c['aspect']*tan(e)/tan(radians(c['horizontalFovDeg']/2)))
            self.assertAlmostEqual(y, ref['upperXY'][1], delta=.00051)
            ray = march(c['cameraHeightKm'], panel_ray(WIDTH/2, y))
            self.assertAlmostEqual(ray.direction[1], sin(e))
            self.assertEqual(ray.ground, ref['hitGround'])
            self.assertFalse(ray.sun_disc)
            self.assertEqual(len(ray.samples), ref['points'])
            self.assertAlmostEqual(ray.column, ref['column'], delta=5.1e-7)
            if ref['id'] == 'B':
                for sample, expected in zip(ray.samples[7::8], ref['columnAfterEach8'], strict=True):
                    self.assertAlmostEqual(sample.column, expected, delta=5.1e-7)
                self.assertEqual(rgb8(ray.linear()), (98, 142, 188))

    def test_d4_sample_and_pixel_use_identical_centres(self):
        # The marker centre is continuous. The byte comparison uses pixel (540,444).
        b = pixel(75, 540, 444)
        self.assertEqual(b, march(75, panel_ray(540.5, 444.5)))
        self.assertFalse(b.ground or b.direct_sun)
        self.assertEqual(len(b.samples), 32)
        self.assertEqual([rgb8(p.accumulated) for p in b.samples[7::8]],
                         [(13, 26, 44), (71, 107, 150), (96, 139, 185), (97, 141, 187)])
        self.assertEqual(b.samples[-1].accumulated, b.linear())
        previous = 0.
        for p in b.samples:
            self.assertGreater(p.sun_column, 0)
            for i, k in enumerate(BETA):
                expected = exp(-k*(p.sun_column + (previous+p.column)/2))
                self.assertAlmostEqual(p.sunlight[i]*p.camera[i], expected)
            previous = p.column
        for i, value in enumerate(b.linear()):
            self.assertAlmostEqual(sum(p.added[i] for p in b.samples), value)

    def test_ascent_fixed_exposure(self):
        frames = [pixel(h, 540, 164) for h in (2, 24, 48, 75)]
        self.assertEqual([rgb8(ray.linear()) for ray in frames],
                         [(115, 163, 207), (29, 49, 76), (2, 5, 12), (0, 0, 0)])
        self.assertEqual(frames[-1].samples, ())
        self.assertEqual(frames[-1].linear(), BLACK)

    def test_vertical_ray_matches_closed_form(self):
        # When both directions point up the two optical paths sum to a constant.
        h = 2.
        ray = march(h, (0, 1, 0), sun=(0, 1, 0))
        full = 8*(exp(-h/8)-exp(-70/8))
        self.assertAlmostEqual(ray.phase, 3/(8*pi))
        for k, actual in zip(BETA, ray.scattered, strict=True):
            exact = 3/(8*pi)*k*full*exp(-k*full)
            self.assertAlmostEqual(actual/exact, 1., delta=.005)

    def test_shadow_changes_along_the_same_ray(self):
        angle = radians(-24)
        d = (0, sin(angle), cos(angle))
        # A ray travelling towards -Z from each point misses the planet iff y >= R.
        b = march(75, d, sun=(0, 0, -1))
        self.assertEqual(len(b.samples), VIEW_STEPS)
        self.assertTrue(any(p.sun_column is None for p in b.samples))
        self.assertTrue(any(p.sun_column is not None for p in b.samples))
        for p in b.samples:
            shadow = 675 + p.distance*sin(angle) < 600
            self.assertEqual(p.sun_column is None, shadow)
            self.assertEqual(p.added == BLACK, shadow)
        self.assertEqual(march(75, d, sun=(0, -1, 0)).linear(), BLACK)

    def test_ground_and_direct_sun_are_distinct_boundaries(self):
        sun = march(75, (0, 1, 0), sun=(0, 1, 0))
        self.assertTrue(sun.direct_sun)
        self.assertEqual(sun.scattered, BLACK)
        self.assertEqual(rgb8(sun.linear()), (255, 255, 255))
        blocked = march(75, (0, -1, 0), sun=(0, -1, 0))
        self.assertTrue(blocked.sun_disc and blocked.ground)
        self.assertFalse(blocked.direct_sun)
        self.assertEqual(blocked.linear(BLACK), BLACK)
        ground = pixel(75, 540, 496)
        self.assertTrue(ground.ground)
        with self.assertRaises(ValueError):
            ground.linear()
        self.assertEqual(ground.linear(BLACK), ground.scattered)
        for i, value in enumerate(ground.linear((.01, .01, .01))):
            self.assertAlmostEqual(value-ground.scattered[i], .01*exp(-BETA[i]*ground.column))

    def test_inputs(self):
        for bad in ((0, 0, 0), (float('inf'), 0, 1)):
            with self.assertRaises(ValueError):
                march(75, bad)
        with self.assertRaises(ValueError):
            pixel(75, 1080, 0)
        with self.assertRaises(ValueError):
            pixel(75, 540.5, 444)
        with self.assertRaises(ValueError):
            rgb8((0, -1, 0))


if __name__ == '__main__':
    unittest.main()
