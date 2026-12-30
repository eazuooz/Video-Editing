import json
import math
import unittest
from pathlib import Path

import field116_v2 as lab
import reeds116
import score116 as old


class FieldRevision(unittest.TestCase):
    def test_draft_bindings_and_serialization(self):
        path = Path(lab.__file__).parent/'drafts/116-revision-20261230.json'
        draft = json.loads(path.read_bytes())
        experiments = {d['shot']: d for d in draft['experiments']}
        self.assertEqual(set(experiments), set(lab.CUES))
        self.assertEqual(set(experiments), set(lab.LAST_TICK))
        seen = set()
        for r in lab.pilot_packets():
            shot = r['shot']
            self.assertNotIn((shot, r['tick']), seen)
            seen.add((shot, r['tick']))
            self.assertEqual(r['cueIds'], experiments[shot]['cues'])
            prior = experiments[shot]['priorEvidence'].get('pilotFrames', [])
            self.assertEqual(lab.PILOT_POSES[shot], prior)
            self.assertEqual(r, json.loads(json.dumps(r, allow_nan=False)))
        for shot, last in lab.LAST_TICK.items():
            self.assertIn((shot, 0), seen)
            self.assertIn((shot, last), seen)
            self.assertRaises(ValueError, lab.packet, shot, last + 1)
        for bad in ('G1', 'D0', 'D01', 'D14', 1, None, []):
            self.assertRaises(ValueError, lab.packet, bad, 0)
        for bad in (-1, True, 2., '1', None):
            self.assertRaises(ValueError, lab.packet, 'D5', bad)

    def test_same_root_overlay_and_four_sections(self):
        for t, focus in ((0, 0), (60, 1), (120, 2)):
            r = lab.packet('D1', t)
            self.assertEqual(r['primarySurface'], 3)
            self.assertEqual(r['probeRoot'], [0, 4, 8])
            for j, x in enumerate((0, 2, 4)):
                pts = lab.centreline(r, r['probeRoot'][j])
                self.assertEqual(pts[0], [x, 0., 0.])
                self.assertAlmostEqual(pts[-1][0]-x, .4 * r['probeBrightness'][j])
                self.assertEqual(old.project(r['top'], pts[0]), old.project(r['top'], [x, 0, 0]))
            self.assertAlmostEqual(r['probeTipMetres'][focus], .4)
        self.assertEqual(lab.packet('D2', 60)['probeOffsets'], [.4]*5)
        self.assertEqual(lab.packet('D2', 120)['probeOffsets'], [0., .025, .1, .225, .4])
        self.assertRaises(ValueError, lab.centreline, r, -1)
        self.assertRaises(ValueError, lab.centreline, r, 72)

    def test_same_layout_and_camera_for_three_phases(self):
        a, b, c = [lab.packet('D3', p * 121) for p in range(3)]
        for key in ('top', 'roots', 'speed', 'modelSeconds', 'blades'):
            self.assertEqual(a[key], b[key])
            self.assertEqual(b[key], c[key])
        self.assertEqual(a['blades'], 72)
        uniform = [lab.centreline(a, j)[-1][0] - a['roots'][3*j] for j in range(72)]
        self.assertLess(max(uniform)-min(uniform), 1e-12)
        self.assertGreater(max(b['probeTipMetres'])-min(b['probeTipMetres']), .05)
        for t, j in ((0, 0), (60, 1), (120, 2)):
            r = lab.packet('D3', 242+t)
            self.assertEqual(r['phaseTick'], t)
            self.assertAlmostEqual(r['probeTipMetres'][j], .4)

    def test_lag_uses_real_ticks_and_reversal_keeps_bend_sign(self):
        report = lab.summary()
        self.assertFalse(report['nativeVerified'])
        self.assertEqual(report['arrivals']['D4']['peakTicksFromStart'], [0, 60])
        self.assertEqual(report['arrivals']['D5']['peakTicksFromStart'], [0, 30])
        self.assertEqual(report['arrivals']['D13']['peakTicksFromStart'], [60, 0])
        self.assertEqual(report['arrivals']['D5']['delaySeconds'], .5)
        self.assertGreater(lab.packet('D5', 30)['probeTipMetres'][1],
                           lab.packet('D5', 31)['probeTipMetres'][1])
        self.assertAlmostEqual(lab.packet('D5', 60)['probeTipMetres'][0], 0.)
        self.assertEqual(lab.packet('D13', 61)['peakTicks'], [120, 60])
        for t in range(61):
            r = lab.packet('D13', 120-t)
            self.assertEqual(r['probeOffsets'], lab.packet('D4', t)['probeOffsets'])
            self.assertGreaterEqual(min(r['probeOffsets']), 0.)

    def test_uploads_match_shared_geometry_for_entire_trial(self):
        for t in range(121):
            a, b = lab.packet('D6', t), lab.packet('D7', t)
            self.assertEqual(a['uploads'], 720)
            self.assertEqual(b['uploads'], 0)
            self.assertEqual(a['roots'], b['roots'])
            self.assertEqual(a['vertices'], b['vertices'])
            self.assertEqual(b['updatedXYZ'], [])
            # Independent reconstruction using the Unity strip template.
            for j in range(72):
                x, z, layer = b['roots'][3*j:3*j+3]
                q = old.strength(b, x, z, layer)
                for k in range(10):
                    u, h, _ = b['templateXYZ'][3*k:3*k+3]
                    p = j*30 + k*3
                    self.assertLess(math.dist(a['updatedXYZ'][p:p+3],
                                              [u+x+.4*q*h*h, h, z]), 1e-12)

    def test_distance_rule_uses_swept_geometry_not_fixed_ids(self):
        for shot, tick, budget in (
            ('D8', 0, (1, 640, 512)), ('D8', 30, (4, 2560, 2048)),
            ('D9', 29, (4, 2560, 2048)), ('D9', 30, (4, 1792, 1280)),
            ('D10', 25, (3, 1536, 1152)),
        ):
            r = lab.packet(shot, tick)
            self.assertEqual((r['groups'], r['vertices'], r['triangles']), budget)
            self.assertEqual(sum(r['perGroup']), budget[2])
        cam = lab.packet('D9', 30)['top']
        self.assertEqual(lab.plot_state(cam)['segments'], [4, 4, 1, 1])
        moved = lab.plot_state(dict(cam, eye=[-8., .5, 4.5]))
        self.assertEqual(moved['segments'], [1, 1, 1, 4])
        self.assertEqual(moved['nearestMetres'][3], 0.)
        for distance, expected in ((7.99999, 4), (8., 1), (8.00001, 1)):
            state = lab.plot_state(dict(cam, eye=[0., .5, -old.HALF-distance]))
            self.assertEqual(state['segments'][0], expected)
        self.assertRaises(ValueError, lab.plot_state, dict(cam, eye=[0., math.inf, 0.]))

    def test_culling_does_not_discard_a_visible_tip(self):
        for t in range(61):
            r = lab.packet('D10', t)
            self.assertEqual(r['submit'][3], int(t <= 24))
            self.assertEqual(r['behind'][3], int(t >= 52))
            self.assertEqual(r['segments'], [4, 4, 1, 1])
            for j in range(256):
                group = j//64
                box = r['areaBoxes'][group*6:group*6+6]
                for point in old.ribbon(lab.centreline(r, j))['vertices']:
                    self.assertTrue(all(lo <= v+1e-10 and v <= hi+1e-10
                                        for lo, v, hi in zip(box[:3], point, box[3:])))
                    xy = old.project(r['top'], point)
                    if xy and 0 <= xy[0] <= 1080 and 0 <= xy[1] <= 540:
                        self.assertEqual(r['submit'][group], 1)
        self.assertEqual(lab.packet('D10', 24)['partial'][3], 1)
        # An orthographic view can pass entirely through the middle of
        # an area without containing any of its eight corners.
        narrow = old.ortho((1., .5, .875), .5)
        self.assertEqual(lab.plot_state(narrow)['submit'], [1, 0, 0, 0])

    def test_ripple_is_bounded_and_reversible_to_the_control(self):
        peak_ticks = []
        max_change = 0.
        for t in range(121):
            r = lab.packet('D11', t)
            self.assertIn('rootOffsetXZ', r['requiredFeatures'])
            for j, q in enumerate(r['rootLight']):
                x, z, layer = r['roots'][3*j:3*j+3]
                b = reeds116.texture(x, layer, t/60)
                self.assertTrue(0 <= q <= 1)
                if t <= 30:
                    self.assertEqual(b, q)
                max_change = max(max_change, abs(q-b))
                self.assertEqual(lab.centreline(r, j)[0], [x, 0., z])
            peak_ticks.append(r['probeTipMetres'])
        self.assertGreater(max_change, .15)
        self.assertEqual([max(range(121), key=col.__getitem__) for col in zip(*peak_ticks)],
                         [0, 60, 120])

    def test_flag_and_grass_share_direction_with_fixed_pins(self):
        start = lab.packet('D12', 0)
        for t in (0, 30, 45, 60, 75, 90, 120):
            r = lab.packet('D12', t)
            self.assertIn('flagMesh', r['requiredFeatures'])
            self.assertEqual(r['flagXYZ'][:6], start['flagXYZ'][:6])
            self.assertEqual(len(r['flagIndices']), 72)
            self.assertEqual(set(r['flagIndices']), set(range(26)))
            cloth = r['flagXYZ']
            for k in range(0, len(cloth), 3):
                x, y = old.project(r['top'], cloth[k:k+3])
                self.assertTrue(0 < x < 1080 and 0 < y < 540)
            dx, dz = r['windXZ']
            self.assertAlmostEqual(cloth[-6]-cloth[0], .94*dx)
            self.assertAlmostEqual(cloth[-4]-cloth[2], .94*dz)
            for j, b in enumerate(r['rootLight']):
                blade = lab.centreline(r, j)
                self.assertEqual(blade[0], lab.centreline(start, j)[0])
                self.assertAlmostEqual(blade[-1][0]-blade[0][0], .40*b*dx)
                self.assertAlmostEqual(blade[-1][2]-blade[0][2], .40*b*dz)
        self.assertAlmostEqual(lab.packet('D12', 120)['windXZ'][1], 1.)


if __name__ == '__main__':
    unittest.main()
