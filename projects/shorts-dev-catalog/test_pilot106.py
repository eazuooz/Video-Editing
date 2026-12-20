"""106 geometry and projection checks. No editor, capture or media reads."""
import csv
from io import StringIO
import json
import math
from pathlib import Path
import unittest

from PIL import ImageFont
import pilot106 as pilot
from score106 import VIEWS, pose, JOINT


class RecoveryPilot(unittest.TestCase):
    def test_input_pins_and_readonly_cargo(self):
        for mode, count in [('probe', 56), ('pilot', 288)]:
            rows = pilot.frames(mode)
            cfg, code, settings, data = pilot.inputs(mode, rows)
            self.assertEqual(cfg['count'], count)
            self.assertEqual(cfg['score'], pilot.digest(data))
            self.assertEqual(cfg['source'], pilot.digest(code))
            self.assertEqual(cfg['settings'], pilot.digest(settings))
            self.assertIn(b'MeshUtility.AcquireReadOnlyMeshData', code)
            self.assertNotIn(b'SaveAndReimport', code)
            self.assertEqual({r['view'] for r in rows}, set(range(1, 15)))
            self.assertEqual({r['id'] for r in rows}, set(VIEWS))
            self.assertEqual([json.loads(line) for line in data.splitlines()],
                             [pilot.scene(row) for row in rows])
            asset = pilot.R/pilot.unity/Path(settings.decode().strip())
            self.assertEqual(pilot.sha(asset), cfg['asset'])
            self.assertEqual(pilot.sha(Path(str(asset)+'.meta')), cfg['meta'])
        self.assertRaises(ValueError, pilot.inputs, 'probe', rows)
        self.assertRaises(ValueError, pilot.frames, 'final')

    def test_every_tick_fits_both_views(self):
        low = 540
        for i in VIEWS:
            for tick in range(61):
                row = pose(i, tick)
                views = pilot.scene(row)['cameras']
                self.assertNotEqual(views[:7], views[7:])
                for j in (0, 1):
                    cam = views[j*7:j*7+7]
                    self.assertEqual(len(pilot.markers(row, j)), 3)
                    points = [*pilot.extent(row, j), *pilot.markers(row, j)]
                    if row['view'] in (12, 13) and j:
                        points.extend([(x, 1, -45) for x in (-54, 102)])
                    for point in points:
                        x, y = pilot.project(cam, point, j)
                        y -= 540*j
                        low = min(low, x, 1080-x, y, 540-y)
        self.assertGreater(low, 30)

    def test_axis_scale_and_no_perspective(self):
        cam = pilot.camera(pose(7, 0), 1)
        self.assertEqual(pilot.project(cam, cam[:3], 1), [540, 810])
        self.assertEqual(pilot.project(cam, [0, 29, 150], 1), [540, 810])
        self.assertEqual(pilot.project(cam, [30, 39, -20], 1), [765, 735])
        for j in (0, 1):
            cam = pilot.camera(pose(46, 30), j)
            centre, direction = cam[:3], cam[3:6]
            at = [a+b for a, b in zip(centre, direction)]
            self.assertLess(math.dist(pilot.project(cam, at, j), (540, 270+540*j)), 1e-8)
        self.assertRaises(ValueError, pilot.project, [1, 1, 1, 0, 1, 0, 10], [0, 0, 0], 0)
        self.assertRaises(ValueError, pilot.camera, pose(7, 0), 2)

    def test_swivels_and_rigid_links(self):
        for p in pilot.frames('pilot'):
            for j, x in enumerate(p['x']):
                if p['mode']:
                    for leg in range(j*4, j*4+4):
                        a, b, c = (pilot.xyz(p, key, leg) for key in ('hip', 'knee', 'foot'))
                        self.assertAlmostEqual(math.dist(a, b), JOINT)
                        self.assertAlmostEqual(math.dist(b, c), JOINT)
                        self.assertEqual(c[1] == 0., bool(p['contact'][leg]))
                else:
                    a, d = math.radians(p['tilt'][j]), p['slot'][j]
                    self.assertTrue(26 < d < 36)
                    for k, key in ((-1, 'left'), (1, 'right')):
                        self.assertAlmostEqual(x+k*d*math.cos(a), x+30*k)
                        self.assertAlmostEqual(p['height'][j]+k*d*math.sin(a), p[key][j])
            self.assertEqual(len(pilot.labels(p)), 2)

    def test_diagnostics_use_the_two_camera_clocks(self):
        rows = [pose(3, 0), pose(37, 12), pose(46, 32), pose(53, 31)]
        buf = StringIO()
        writer = csv.writer(buf)
        writer.writerow(pilot.HEADER)
        for n, row in enumerate(rows):
            for j in (0, 1):
                values = []
                for p in pilot.markers(row, j):
                    x, y = pilot.project(pilot.camera(row, j), p, j)
                    values.extend([f'{x:.5f}', f'{y:.5f}'])
                writer.writerow([n, row['id'], row['view'], row['tick'], j, *values])
        data = buf.getvalue()
        self.assertGreater(pilot.check_trace(StringIO(data), rows), 12)
        lines = data.splitlines()
        bad = lines.copy()
        bad[1] = bad[1].rsplit(',', 1)[0]+',0'
        for changed in [bad, lines[:-1], lines+[lines[-1]], lines[:1]+lines[2:]]:
            self.assertRaises(ValueError, pilot.check_trace, StringIO('\n'.join(changed)), rows)
        self.assertRaises(ValueError, pilot.check_trace, StringIO(data), rows[::-1])

    def test_guide_text_and_specific_states(self):
        font = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 35)
        for i in VIEWS:
            labels = {pilot.labels(pose(i, t)) for t in range(61)}
            for a, b in labels:
                self.assertLess(font.getlength(a), 648)
                self.assertLess(font.getlength(b), 860)
        self.assertIn('4.86', pilot.labels(pose(20, 60))[1])
        self.assertIn('40 cm', pilot.labels(pose(30, 60))[1])
        self.assertIn('30 cm  /  40 cm', pilot.labels(pose(42, 60))[1])
        self.assertIn('0개', pilot.labels(pose(46, 32))[1])
        self.assertIn('2개', pilot.labels(pose(46, 33))[1])
        self.assertIn('48 cm', pilot.labels(pose(51, 60))[1])


if __name__ == '__main__':
    unittest.main()
