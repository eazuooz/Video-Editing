"""CPU checks of the 113 numerical experiment and frame-by-frame cue data."""
import json
from pathlib import Path
import unittest
import numpy as np
import ripple113 as r


def read(relative):
    return json.loads((Path(__file__).parent / relative).read_text(encoding='utf-8-sig'))


class Waves(unittest.TestCase):
    def test_match_independent_study(self):
        study = read('trials/113-lead.json')['numericStudy']
        inputs = dict(N=r.N, stepM=r.CELL, hz=r.FPS, c=r.SPEED, waveCourant=r.COURANT,
                      gamma=r.DAMP, inputDepthMm=r.DEPTH, sigmaCells=r.SIGMA,
                      radiusCells=r.RADIUS, centre=list(r.CENTRE),
                      left=list(r.LEFT), right=list(r.RIGHT))
        for key, value in inputs.items():
            self.assertAlmostEqual(value, study['parameters'][key], places=12)
        self.assertLess(r.COURANT**2, .5)
        for key, value in r.report().items():
            if key == 'maxCentreResidualMm':
                self.assertLess(max(value.values()), 1e-11)
            else:
                self.assertAlmostEqual(value, study[key], places=11)
        h = r.surface('latePair', 45)
        self.assertGreater(np.max(np.abs(h[60, :60])), 1.)
        self.assertGreater(np.max(np.abs(h[60, 61:])), 1.)
        self.assertLess(abs(h[60, 60]), .03)

    def test_contact_and_zero_wall(self):
        patch = r.footprint()
        z, x = np.mgrid[-8:9, -8:9]
        self.assertFalse(patch[x*x+z*z > 64].any())
        np.testing.assert_array_equal(patch, np.rot90(patch))
        self.assertEqual(patch[8, 8], -24.)
        self.assertAlmostEqual(patch.sum(), 0., places=11)
        self.assertGreater(patch[8, 12], 0.)
        waves = r.simulate([(0, 9, 9), (20, 111, 111)], 20)
        self.assertFalse(waves[:, [0, -1], :].any())
        self.assertFalse(waves[:, :, [0, -1]].any())
        self.assertFalse(waves[:20, 80:, 80:].any())
        self.assertEqual(waves[20, 111, 111], -24.)
        with self.assertRaises(ValueError):
            r.surface('leftOnly', 0)[45, 60] = 0.

    def test_superposition_every_point_and_tick(self):
        for t in range(65):
            a, b = r.surface('leftOnly', t), r.surface('rightOnly', t)
            late = r.surface('lateRightOnly', t)
            np.testing.assert_array_equal(late, r.surface('rightOnly', t-9))
            np.testing.assert_allclose(b, a[:, ::-1], atol=1e-11, rtol=0)
            for pair, other in (('together', b), ('latePair', late)):
                residual = r.surface(pair, t) - (a+other)
                self.assertLess(np.max(np.abs(residual)), 1e-11)
        self.assertTrue(np.array_equal(r.surface('latePair', 8), r.surface('leftOnly', 8)))
        self.assertEqual(r.surface('lateRightOnly', 9)[60, 75], -24.)
        coincident = r.simulate([r.A, r.A], 2)
        np.testing.assert_array_equal(coincident, 2*r.simulate([r.A], 2))
        np.testing.assert_array_equal(r.simulate([r.B9, r.A], 10)[10], r.surface('latePair', 10))

    def test_invalid_frames_and_boundary_clipping(self):
        for event in ((0, 8, 60), (0, 60, 112), (-1, 12, 34), (65, 45, 60),
                      (0, 60.5, 60), (True, 45, 60)):
            self.assertRaises(ValueError, r.simulate, [event])
        self.assertRaises(ValueError, r.simulate, [r.B9], 8)
        self.assertRaises(ValueError, r.simulate, [], -1)
        self.assertRaises(ValueError, r.surface, 'absent', 0)
        for frame in (-37, 65, False, 45.5):
            self.assertRaises(ValueError, r.surface, 'leftOnly', frame)
            self.assertRaises(ValueError, r.spray, frame)
        for args in ((64, 45, 60), (1, 0, 60), (0, 60, 120), (-1, 60, 60)):
            self.assertRaises(ValueError, r.probe, *args)

    def test_four_neighbours_and_inertia(self):
        self.assertGreater(r.pose(18, 0)['probe']['push'], 0.)
        self.assertLess(r.pose(19, 0)['probe']['push'], 0.)
        for t in range(64):
            row = r.probe(t, 45, 60)
            self.assertEqual(len(row['neighbours']), 4)
            self.assertAlmostEqual(row['following'], row['current']+row['push']+row['inertia'])
        t3, t4 = r.probe(3, 45, 60), r.probe(4, 45, 60)
        self.assertLess(abs(np.mean(t3['neighbours'])-t3['current']), .1)
        self.assertLess(t4['push'], 0.)
        self.assertGreater(t4['following'], t4['current'])

    def test_walk(self):
        events = r.contacts('walk', 24)
        self.assertEqual([e['foot'] for e in events], [0, 1, 0])
        self.assertEqual([e['atContact'] for e in events], [False, True, False])
        for t in (0, 23):
            np.testing.assert_array_equal(r.surface('walk', t), r.surface('leftOnly', t))
        for j, (frame, x, z) in enumerate(r.RUNS['walk'][1:], 1):
            before = r.simulate(r.RUNS['walk'][:j], frame)
            diff = r.surface('walk', frame) - before[-1]
            np.testing.assert_allclose(diff[z-8:z+9, x-8:x+9], r.footprint(), atol=1e-12)


class Timeline(unittest.TestCase):
    def test_draft_coverage_clock_and_continuity(self):
        draft = read('drafts/113-pilot.json')
        self.assertEqual({e['shot']: e['cues'] for e in draft['experiments']},
                         {key: row['cues'] for key, row in r.model().items()})
        self.assertEqual(set(r.VIEWS), set(r.CLOCK))
        for i, (a, b) in r.CLOCK.items():
            rows = [r.pose(i, t) for t in range(61)]
            json.dumps(rows, allow_nan=False)
            self.assertEqual({row['frame'] for row in rows}, set(range(a, b+1)))
            self.assertEqual(r.pose(i, 120, 120)['frame'], b)
            self.assertEqual(r.pose(i, 30, 120)['seconds'], .5)
            if i+1 in r.CLOCK and i not in (8, 24, 32, 36, 45):
                self.assertEqual(b, r.CLOCK[i+1][0])
        for params in ((3, 1), (27, 0), (50, 0), (7, 1, 0), (15, -1), (29, 61), (12, .5)):
            self.assertRaises(ValueError, r.pose, *params)

    def test_pilot_and_scene(self):
        rows = r.pilot_rows()
        keys = [(row['id'], row['tick']) for row in rows]
        self.assertEqual(keys, sorted(set(keys)))
        for i in r.VIEWS:
            self.assertTrue({(i, 0), (i, 30), (i, 60)}.issubset(keys))
        for row in rows:
            packet = r.scene(row)
            for p in packet['panels']:
                self.assertEqual(len(p['profile']), 121)
                self.assertEqual(p['profile'][60], p['centreMm'])
                if 'partsMm' in p:
                    self.assertAlmostEqual(sum(p['partsMm']), p['centreMm'], places=11)
        before, after = r.pose(14, 0)['markers'], r.pose(15, 0)['markers']
        self.assertEqual([p['heightMm'] for p in before], [0., 0.])
        self.assertLess(after[0]['heightMm'], 0.)
        self.assertGreater(after[1]['heightMm'], 0.)
        rows[-1]['panels'][0]['centreMm'] += 1.
        self.assertRaises(ValueError, r.scene, rows[-1])

    def test_landings_and_same_time_readouts(self):
        final = {row['frame']: row for row in r.pilot() if row['view'] == 11}
        self.assertTrue({-1, 0, 1, 8, 9, 10, 44, 45, 46, 53, 54, 55, 64}.issubset(final))
        for t in (0, 9):
            a, b = (p['contacts'] for p in final[t]['panels'])
            self.assertEqual([p['atContact'] for p in a], [t == 0, t == 0])
            self.assertEqual([p['atContact'] for p in b], [t == 0, t == 9])
            self.assertEqual(b[1]['jumpMm'] > 0., t == 0)
        self.assertEqual(r.pose(32, 60)['panels'][0]['centreMm'], final[45]['referenceMm'])
        for i, t, side in ((36, 45, 0), (42, 45, 1), (43, 45, 1), (45, 54, 1)):
            self.assertEqual(r.pose(i, 60)['panels'][0], final[t]['panels'][side])

    def test_spray_thresholds_and_controls(self):
        drops = list(r._drops())
        self.assertTrue(drops)
        for t, x, z, h, speed in drops:
            now = r.surface('leftOnly', t)
            sx = now[z, x+1]-now[z, x-1]
            sz = now[z+1, x]-now[z-1, x]
            self.assertGreater(np.hypot(sx, sz)/(2000*r.CELL), .06)
            self.assertGreater((h-r.surface('leftOnly', t-1)[z, x])*.06, .025)
            self.assertGreaterEqual(h, 0.)
            self.assertGreater(speed, 0.)
        self.assertEqual(r.spray(-1), [])
        self.assertEqual(r.spray(64), [])
        for t in range(61):
            left, right = r.pose(7, t)['panels']
            self.assertEqual(left['contacts'], right['contacts'])
            self.assertEqual(left['sprayXYZ'], right['sprayXYZ'])
            for i in (46, 47, 48):
                row = r.pose(i, t)
                left, right = row['panels']
                self.assertEqual(left['run'], right['run'])
                self.assertEqual(left['centreMm'], right['centreMm'])
                self.assertFalse(left['sprayXYZ'])
                self.assertEqual(right['sprayOn'], row['frame'] < r.SPRAY_OFF)
        self.assertTrue(r.pose(47, 60)['panels'][1]['sprayXYZ'])
        self.assertTrue(r.spray(r.SPRAY_OFF))
        self.assertFalse(r.pose(48, 5)['panels'][1]['sprayXYZ'])


if __name__ == '__main__':
    unittest.main()
