"""No renderer or footage needed. Compare the CPU probes to the 110 study."""
import json
from math import dist, exp, hypot, pi
from pathlib import Path
import unittest

import shaft110 as s


class Attic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lead = Path(__file__).with_name('trials')/'110-lead.json'
        cls.study = json.loads(lead.read_bytes())['testDesign']
        cls.expected = cls.study['expected']
        cls.coarse = s.Grid(8)
        cls.fine = s.Grid(64)

    def test_layout_and_lit_samples_match_the_study(self):
        layout = self.study['geometry']
        self.assertEqual(layout['camera'], list(s.CAMERA))
        self.assertEqual(layout['towardSunUnnormalized'], list(s.SUN))
        self.assertEqual(layout['window'], dict(z=s.WALL, x=list(s.WINDOW_X), y=list(s.WINDOW_Y)))
        self.assertEqual(layout['plankY'], list(s.PLANK_Y))
        pixel = s.view_ray(s.pixel_uv(539, 539))
        for name, ray in [('screenCenter', s.FORWARD), ('pixel539x539', pixel)]:
            opened, blocked = s.march(ray, plank=False), s.march(ray)
            self.assertEqual([p.point[2] for p in opened.samples], self.expected['zCenters'])
            self.assertEqual(opened.lit_z, self.expected[name+'LitBefore'])
            self.assertEqual(blocked.lit_z, self.expected[name+'LitAfter'])
            self.assertEqual(len(opened.lit_z), 6)
            self.assertTrue(all(p.window[2] == 6 for p in opened.samples))
            self.assertEqual(blocked.result.scattered, 0)
            self.assertGreater(blocked.result.linear(.1), 0)  # Separate surface contribution.

    def test_clear_dust_and_incoming_and_outgoing_transmission(self):
        clean = s.march(s.TRACK, dust=0)
        self.assertEqual(clean.result, s.Light(0., 1.))
        self.assertEqual(clean.result.linear(.36), .36)
        dusty = s.march(s.TRACK)
        self.assertEqual(dusty.lit_z, clean.lit_z)
        total = 0.
        for sample in dusty.samples:
            a = dist(sample.window, sample.point)
            b = dist(s.CAMERA, sample.point)
            self.assertAlmostEqual(sample.sun_transmission, exp(-.16*a))
            self.assertAlmostEqual(sample.eye_transmission, exp(-.16*b))
            step = hypot(.5, .05)
            self.assertAlmostEqual(sample.length, step)
            added = 8*.12*step*exp(-.16*(a+b))/(4*pi) if sample.lit else 0.
            self.assertAlmostEqual(sample.added, added)
            total += added
            self.assertAlmostEqual(sample.accumulated.scattered, total)
            self.assertAlmostEqual(sample.accumulated.transmission, exp(-.16*(b+step/2)))
        self.assertGreater(total, 0)
        self.assertAlmostEqual(dusty.result.linear(.36), total+.36*exp(-.16*hypot(6,.6)))

    def test_first_surface_shortens_the_last_cell(self):
        self.assertEqual(s.march(depth=0).result, s.Light(0., 1.))
        early = s.march(s.TRACK, depth=1.5)
        self.assertEqual(early.lit_z, [])
        clipped = s.march(s.TRACK, depth=1.8)
        self.assertEqual(len(clipped.samples), 4)
        self.assertAlmostEqual(clipped.samples[-1].point[2], 1.65)
        self.assertAlmostEqual(clipped.samples[-1].length, hypot(.3, .03))
        self.assertAlmostEqual(clipped.result.transmission, exp(-.16*hypot(1.8,.18)))
        self.assertGreater(clipped.result.scattered, 0)
        self.assertLess(clipped.result.scattered, s.march(s.TRACK).result.scattered)

    def test_sun_leaves_before_the_window(self):
        yaw = self.expected['yawRightDegrees']
        self.assertAlmostEqual(s.project((-.6, 0, 6), yaw)[0],
                               self.expected['projectedWindowRightAtYaw'])
        self.assertAlmostEqual(s.project(s.FORWARD, yaw)[0],
                               self.expected['projectedFormerCenterAtYaw'])
        initial, partial, final = (s.comparison(angle) for angle in (0, 10, yaw))
        self.assertGreater(s.project(s.SUN)[0], 0)
        self.assertLess(s.project(s.SUN, 10)[0], 0)
        self.assertGreater(initial['screen'], 0.)
        self.assertGreater(partial['screen'], 0.)
        self.assertGreater(partial['maskPixels'], 0)
        self.assertEqual(final['maskPixels'], 0)
        self.assertEqual(final['screen'], 0.)
        self.assertTrue(all(0 < v < 1 for v in final['uv']))
        for angle in range(23):
            here = s.comparison(angle)
            self.assertEqual(here['litZ'], initial['litZ'])
            self.assertAlmostEqual(here['scattered'], initial['scattered'])
        self.assertGreater(final['scattered'], 0.)

    def test_mask_pixel_count_including_boundary_centres(self):
        self.assertEqual(s.mask_pixels(plank=False), 216*324)
        self.assertEqual(s.mask_pixels(), 216*(324-18))
        self.assertFalse(s.mask((-.01, .6), yaw=22))
        for yaw in (0, 10, 22):
            for size in (30, 45, 64, 180):
                for plank in (False, True):
                    brute = sum(s.mask(((x+.5)/size, (y+.5)/size), yaw, plank)
                                for x in range(size) for y in range(size))
                    self.assertEqual(s.mask_pixels(yaw, plank, size), brute)

    def test_grid_cost_and_sample_positions(self):
        for grid, expected in zip((self.coarse, self.fine), self.expected['grid'], strict=True):
            self.assertEqual([s.COLUMNS, grid.rows, s.LAYERS], expected['resolution'])
            self.assertEqual(grid.cells, expected['cells'])
            self.assertEqual(grid.cells, sum(len(ray.samples) for row in grid.rays for ray in row))
            for j, ref in enumerate(expected['centerColumnNearestRows'], grid.rows//2-1):
                ray = grid.rays[j][s.COLUMNS//2]
                self.assertEqual(ray.lit_z, ref['litZ'])
                for sample in ray.samples:
                    x, y, z = sample.point
                    self.assertEqual(x, 0.)
                    self.assertAlmostEqual((y-1.5)/z, ref['slope'])
        self.assertEqual(self.fine.cells, 8*self.coarse.cells)

    def test_plank_shadow_is_missed_restored_and_removed(self):
        uv = s.pixel_uv(539, 539)
        open_grid = s.Grid(64, plank=False)
        for grid in (self.coarse, self.fine, open_grid):
            above = grid.read((.5, .6)).scattered
            self.assertGreater(above, 0)
            self.assertAlmostEqual(above, grid.read((.5, .4)).scattered)
        self.assertEqual(self.fine.read(uv).scattered, 0)
        self.assertGreater(open_grid.read(uv).scattered, 0)
        self.assertGreater(self.coarse.read(uv).scattered, 0)
        self.assertEqual(self.coarse.read(uv), s.Grid(8, plank=False).read(uv))
        self.assertEqual(self.fine.read(uv).transmission, open_grid.read(uv).transmission)

    def test_grid_sharing_interpolates_scattering_and_transmission(self):
        g = self.coarse
        self.assertEqual(g.read((.5, .5), 0), s.Light(0., 1.))
        self.assertEqual(g.read((0, 0)), g.rays[0][0].result)
        self.assertEqual(g.read((1, 1)), g.rays[-1][-1].result)
        # Halfway between two columns, two rows and two cumulative depth slices.
        actual = g.read((23/45, 4/8), 2.25)
        neighbours = [g.rays[y][x].samples[z].accumulated
                      for x in (22, 23) for y in (3, 4) for z in (3, 4)]
        self.assertAlmostEqual(actual.scattered, sum(v.scattered for v in neighbours)/8)
        self.assertAlmostEqual(actual.transmission, sum(v.transmission for v in neighbours)/8)

    def test_invalid_inputs(self):
        for bad in (lambda: s.pixel_uv(-1, 0), lambda: s.pixel_uv(0, s.SIZE),
                    lambda: s.march(depth=7), lambda: s.march((0, 0, 0)),
                    lambda: s.march(dust=-1), lambda: s.march(dust=float('nan')),
                    lambda: s.project((0, 0, -1)), lambda: s.view_ray((1.1, .5)),
                    lambda: self.coarse.read((-.1, .5)), lambda: s.Grid(0),
                    lambda: s.Light(0, 1).linear(-1)):
            with self.assertRaises(ValueError):
                bad()


if __name__ == '__main__':
    unittest.main()
