"""Lightweight mathematical and synthetic trace tests. No engine, staging, or capture."""
import json
from math import acos, degrees, dist, hypot
import unittest
from unittest.mock import patch

from PIL import Image

import concertina111 as c
import pilot111 as p


def synthetic(shot, frame, panel):
    points = c.geometry(shot, panel)
    counts = [0, 32000, 2400, 1600, 650, 560, 8800, 900]
    counts[0] = c.PANELS[panel][2]*c.PANELS[panel][3]-sum(counts)
    return dict(frame=frame, panel=panel, **{k: shot[k] for k in p.IDENTITY}, visible=counts,
                pixels=[x for name in c.POINTS for x in points[name]],
                measurements=[30., 27., 30., 27.]+[shot[k] for k in
                    ('angle', 'distance', 'wristGap', 'leftGap', 'rightGap', 'orientationError', 'width', 'rail')])


class ConcertinaPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = list(c.sequence())
        cls.rows = list(c.pilot())

    def at(self, view, index, group=None):
        return next(r for r in self.all if r['view'] == view and r['index'] == index
                    and (group is None or group == r['group']))

    def test_packet_is_read_only(self):
        with patch.object(p.subprocess, 'Popen', side_effect=AssertionError), \
             patch.object(p, 'write_once', side_effect=AssertionError), \
             patch.object(p, 'store', side_effect=AssertionError):
            key, cfg, settings, score = p.prepare()
        self.assertRegex(key, r'^[a-f0-9]{16}$')
        self.assertEqual(len(settings.splitlines()), 4)
        self.assertEqual(len(cfg['assets']), 8)
        self.assertEqual(cfg['count'], len(self.rows))
        self.assertFalse(cfg['gameFootageReviewed'])
        self.assertEqual([json.loads(x) for x in score.splitlines()], json.loads(json.dumps(self.rows)))
        self.assertEqual(len(self.all), 860)
        self.assertEqual(len(self.rows), 140)
        self.assertEqual({r['id'] for r in self.rows}, set(range(4, 33)) | set(range(35, 42)))

    def test_views_and_readback(self):
        for s in self.all:
            for panel in range(2):
                points = c.geometry(s, panel)
                self.assertGreater(min(c.margin(points[k], panel) for k in c.required(s, panel)), 55)
        for i, s in enumerate(self.rows):
            for panel in range(2):
                fields = p.match_trace(s, i, panel, synthetic(s, i, panel))
                self.assertAlmostEqual(fields['wristGap375'], c.visible_gap(s, panel))
                self.assertAlmostEqual(fields['projectionErrorPx'], 0)

    def test_swap_ab(self):
        control = {r['index']: r for r in self.rows if r['view'] == 1 and r['id'] != 4}
        tracked = {r['index']: r for r in self.rows if r['view'] == 6}
        self.assertEqual(control.keys(), tracked.keys())
        for i, s in control.items():
            for k in ('rightWrist', 'rightElbow', 'rightHandle', 'leftPlate', 'leftHandle',
                      'rightPlate', 'rightYaw', 'width', 'target', 'wide', 'detail'):
                self.assertEqual(s[k], tracked[i][k])
            self.assertEqual(control[0]['leftWrist'], s['leftWrist'])
            self.assertLess(tracked[i]['leftGap'], 1e-8)
            self.assertEqual(s['track'], False)
        self.assertGreater(c.visible_gap(control[1]), 99)
        self.assertAlmostEqual(control[1]['leftGap'], 16)

    def test_handle_is_not_wrist(self):
        right = next(r for r in self.rows if r['id'] == 8)
        self.assertEqual(c.required(right, 1), ('rightWrist', 'rightPalm', 'rightHandle'))
        s = self.at(2, 0)
        self.assertAlmostEqual(dist(s['leftHandle'], s['target']), hypot(5, 1, 6))
        large = self.at(3, 1)
        self.assertEqual(s['rightHandle'], large['rightHandle'])
        self.assertEqual(s['target'], large['previousTarget'])
        self.assertGreater(large['distance'], s['distance'])

    def test_normal_to_d4_and_swivel_trail(self):
        for r in self.all:
            if r['view'] == 4:
                points = c.geometry(r, 1)
                a = c.rig.sub(points['leftShoulder'], points['leftElbow'])
                b = c.rig.sub(points['leftWrist'], points['leftElbow'])
                self.assertAlmostEqual(hypot(*a), 30*10.8)
                self.assertAlmostEqual(hypot(*b), 27*10.8)
                angle = degrees(acos(c.rig.dot(a, b)/(hypot(*a)*hypot(*b))))
                self.assertAlmostEqual(r['angle'], angle)
        first, out = self.at(5, 0), self.at(5, 60)
        self.assertEqual(first['angle'], out['angle'])
        self.assertEqual(first['leftWrist'], out['leftWrist'])
        self.assertGreater(dist(first['leftElbow'], out['leftElbow']), 14)
        self.assertEqual(tuple(out['trail'][-3:]), out['leftElbow'])
        self.assertGreater(len(out['trail']), 30)

    def test_rail_transition_and_return(self):
        for v in (7, 8):
            last = self.at(v, 60, 'slide')
            first = self.at(v, 60, 'play')
            for key in ('width', 'rail', 'leftPlate', 'leftHandle', 'target', 'leftWrist'):
                self.assertEqual(last[key], first[key])
        out = self.at(7, 60, 'slide')
        returned = self.at(8, 60, 'slide')
        self.assertAlmostEqual(out['wristGap'], 5.687026115, places=6)
        self.assertGreater(c.visible_gap(out), 26)
        self.assertAlmostEqual(c.visible_gap(returned), 0)
        self.assertEqual(out['leftPlate'], returned['leftPlate'])
        # Playback begins and ends at the maximum (60), passing through
        # the closed endpoint 120 once. 0 is the same closed pose.
        for i in range(1, 121):
            a, b = self.at(7, i, 'play'), self.at(8, i, 'play')
            self.assertEqual(a['width'], b['width'])
            self.assertEqual(a['leftPlate'], b['leftPlate'])
            self.assertLess(b['leftGap'], 1e-8)

    def test_reject_occlusion_drift_and_wrong_pose(self):
        shot = self.at(7, 60, 'slide')
        for field, k, value in (('visible', 2, 0), ('pixels', 6, -1.), ('measurements', 7, 0.),
                                ('measurements', 9, float('nan')), ('measurements', 0, 31.)):
            row = synthetic(shot, 3, 1)
            if field == 'visible':
                row['visible'][0] += row[field][k]
            row[field][k] = value
            with self.assertRaises(ValueError):
                p.match_trace(shot, 3, 1, row)
        with self.assertRaises(ValueError):
            p.match_trace(shot, 3, 0, synthetic(shot, 3, 1))
        with self.assertRaises(ValueError):
            p.marks(shot, Image.new('RGB', (375, 375)))

    def test_calibration_checks_both_fists(self):
        text = ('side,restUpperCm,restForeCm,fixedUpperCm,fixedForeCm,fistVertices\n'
                'L,31.5,24.6,30,27,77\nR,31,24.8,30,27,73\nperformer,640,733,20\nbarrel,35,72')
        self.assertEqual(p.calibration(text)['R']['fixedCm'], [30, 27])
        with self.assertRaises(ValueError):
            p.calibration(text.replace(',73\n', ',0\n'))


if __name__ == '__main__':
    unittest.main()
