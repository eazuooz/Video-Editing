"""Check the analytic, rigid two-link demo independently of any animator or asset."""
import json
from math import acos, degrees, dist, hypot, isclose, nan
import unittest

import grip111 as g


class Geometry(unittest.TestCase):
    def test_inverse_grip_at_rotated_handle(self):
        for yaw in (-37., 0., 72.):
            handle = g.Pose((2., 3., 4.), yaw)
            wrist = handle @ g.LEFT_GRIP.inverse()
            contact = wrist @ g.LEFT_GRIP
            self.assertLess(dist(contact.p, handle.p), 1e-10)
            self.assertAlmostEqual(contact.yaw, yaw)
            self.assertAlmostEqual(dist(handle.p, wrist.p), hypot(*g.LEFT_GRIP.p))
            self.assertNotEqual(wrist.yaw, handle.yaw)

    def test_inner_and_outer_limits_without_stretch(self):
        shoulder = (0., 0., 0.)
        for a, b in ((30.,27.), (27.,30.), (29.,29.)):
            for d in (1., 3., 4., 35., 57., 58., 70.):
                row = g.solve(shoulder, (d,0.,0.), a=a, b=b)
                wrist, elbow = row['wrist'], row['elbow']
                self.assertAlmostEqual(dist(shoulder, elbow), a)
                self.assertAlmostEqual(dist(elbow, wrist), b)
                self.assertAlmostEqual(wrist[0], max(abs(a-b), min(a+b, d)))
                if d >= a+b:
                    self.assertAlmostEqual(row['elbowDegrees'], 180.)
                if d <= abs(a-b):
                    self.assertAlmostEqual(row['elbowDegrees'], 0.)

    def test_singular_guide_reuses_previous_bend(self):
        s, t = (0.,0.,0.), (30.,0.,0.)
        last = g.solve(s, t)['bend']
        for target, guide in ((t, (9.,0.,0.)), ((57.,0.,0.), (0.,1.,0.))):
            self.assertEqual(g.solve(s, target, guide, last)['bend'], last)
        with self.assertRaises(ValueError):
            g.solve(s, t, (9.,0.,0.))

    def test_degenerate_input_is_not_silently_repaired(self):
        s = (0.,0.,0.)
        for p in (s, (1.,2.), (0.,nan,3.)):
            with self.assertRaises(ValueError):
                g.solve(s, p)
        for length in (0., -1., nan):
            with self.assertRaises(ValueError):
                g.solve(s, (4.,5.,6.), a=length)
        for width, rail in ((-1., 0.), (40., -1.), (40., g.OUT+1), (nan, 0.)):
            with self.assertRaises(ValueError):
                g.measure(width, rail)


class Performance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = g.trials()

    def test_draft_and_lead(self):
        report = g.summary()
        self.assertTrue(report['cpuOnly'])
        self.assertFalse(report['assetFitChecked'])
        self.assertEqual(list(report['shots']), [f'D{i}' for i in range(1,9)])
        self.assertEqual(sum(len(s['cues']) for s in report['shots'].values()), 36)
        json.dumps(report, allow_nan=False)

    def test_each_bone_and_actual_inner_angle(self):
        for groups in self.rows.values():
            for sequence in groups.values():
                for r in sequence:
                    self.assertLess(r['rightGap'], 1e-9)
                    self.assertEqual(r['leftArm']['shoulder'], g.LEFT)
                    self.assertEqual(r['rightArm']['shoulder'], g.RIGHT)
                    for arm in (r['leftArm'], r['rightArm']):
                        e, w, s = arm['elbow'], arm['wrist'], arm['shoulder']
                        self.assertAlmostEqual(dist(s,e), 30.)
                        self.assertAlmostEqual(dist(e,w), 27.)
                        u, v = g.sub(s,e), g.sub(w,e)
                        cosine = g.dot(u,v)/(hypot(*u)*hypot(*v))
                        actual = degrees(acos(max(-1., min(1., cosine))))
                        self.assertAlmostEqual(arm['elbowDegrees'], actual, places=5)

    def test_matched_swap_only_enables_tracking(self):
        old, new = self.rows['D1']['swap'], self.rows['D6']['swap']
        self.assertEqual(len(old), len(new))
        self.assertLess(old[0]['leftGap'], 1e-9)
        self.assertAlmostEqual(old[1]['leftGap'], 16.)
        self.assertGreater(min(r['leftGap'] for r in old[1:]), 3.)
        for a,b in zip(old, new):
            for name in ('rightArm','rightPlate','leftPlate','width','rail','leftHandle','target'):
                self.assertEqual(a[name], b[name])
            self.assertEqual(a['leftArm'], old[0]['leftArm'])
            self.assertLess(max(b['wristGap'], b['leftGap'], b['orientationError']), 1e-9)
        self.assertGreater(max(r['orientationError'] for r in old), 1.9)
        self.assertEqual(new[1]['width'], new[-1]['width'])
        self.assertAlmostEqual(new[g.FPS+1]['width'], g.SMALL[1])

    def test_wrist_offset_and_distance_are_not_width(self):
        mark, = self.rows['D2']['mark']
        small, large = self.rows['D3']['compare']
        self.assertEqual(mark, small)
        self.assertAlmostEqual(dist(mark['target'], mark['leftHandle']), hypot(*g.LEFT_GRIP.p))
        self.assertNotEqual(mark['target'], mark['leftHandle'])
        self.assertLess(small['distance'], large['distance'])
        self.assertEqual(small['rightHandle'], large['rightHandle'])
        for r in (small, large):
            self.assertFalse(isclose(r['distance'], r['width']))
            self.assertAlmostEqual(r['distance'], dist(g.LEFT, r['target']))

    def test_open_close_angle_turns_with_distance(self):
        rows = self.rows['D4']['play']
        for values in ([r['distance'] for r in rows], [r['leftArm']['elbowDegrees'] for r in rows]):
            self.assertTrue(all(a < b for a,b in zip(values, values[1:g.FPS+1])))
            for a,b in zip(values, reversed(values)):
                self.assertAlmostEqual(a,b)
        self.assertTrue(all(r['guide'] == g.DOWN for r in rows))
        self.assertLess(max(r['leftGap'] for r in rows), 1e-9)

    def test_bend_only_changes_the_elbow_plane(self):
        rows = self.rows['D5']['bend']
        start = rows[0]['leftArm']
        for r in rows:
            arm = r['leftArm']
            self.assertEqual(start['wrist'], arm['wrist'])
            self.assertAlmostEqual(start['elbowDegrees'], arm['elbowDegrees'])
            self.assertAlmostEqual(g.dot(arm['bend'], g.sub(arm['wrist'], g.LEFT)), 0.)
            self.assertLess(r['wristGap'], 1e-9)
        self.assertGreater(rows[g.FPS]['leftArm']['elbow'][0], start['elbow'][0]+5)
        self.assertLess(dist(start['elbow'], rows[-1]['leftArm']['elbow']), 1e-9)

    def test_slide_changes_only_grip_mount_not_plate_motion(self):
        far, near = self.rows['D7'], self.rows['D8']
        for a,b in zip(far['slide'], reversed(near['slide'])):
            self.assertEqual(a['width'], g.LARGE[1])
            self.assertEqual(a['leftHandle'], b['leftHandle'])
            self.assertEqual(a['target'], b['target'])
        self.assertGreater(far['slide'][-1]['wristGap'], 5.)
        self.assertLess(near['slide'][-1]['wristGap'], 1e-9)
        for a,b in zip(far['play'], near['play']):
            for k in ('leftPlate','rightPlate','rightArm','width','guide'):
                self.assertEqual(a[k], b[k])
            self.assertAlmostEqual(dist(a['leftHandle'], b['leftHandle']), g.OUT)
            self.assertAlmostEqual(a['wristGap'], max(0., a['distance']-57.))
            self.assertAlmostEqual(a['leftGap'], a['wristGap'])
            self.assertLess(max(b['wristGap'], b['leftGap']), 1e-9)
        self.assertLess(far['play'][0]['wristGap'], 1e-9)
        for t in (g.FPS-1, g.FPS, g.FPS+1):
            r = far['play'][t]
            self.assertGreater(r['wristGap'], 5.)
            self.assertAlmostEqual(r['leftArm']['elbowDegrees'], 180.)


if __name__ == '__main__':
    unittest.main()
