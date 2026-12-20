import json
from math import hypot, radians, tau
from pathlib import Path
import unittest

from axle100 import sample
from score100 import pilot_rows, pose
from springs100 import RADIUS


def state(row):
    return {k: v for k, v in row.items() if k not in ('id', 'view', 'tick')}


class MailVanScore(unittest.TestCase):
    def test_pilot_matches_script_and_has_seekable_flat_rows(self):
        draft = json.loads(Path(__file__).with_name('drafts').joinpath('100-pilot.json').read_bytes())
        views = {line['id']: int(line['shot'][1:]) for line in draft['lines']
                 if line['shot'].startswith('D')}
        self.assertEqual(views, {i: int(e['shot'][1:]) for e in draft['experiments'] for i in e['cues']})
        rows = pilot_rows()
        keys = [(r['id'], r['tick']) for r in rows]
        self.assertEqual(keys, sorted(set(keys)))
        self.assertEqual({r['id']: r['view'] for r in rows}, views)
        self.assertEqual({r['view'] for r in rows}, set(range(1, 41)))
        self.assertTrue({(i, t) for i in views for t in (0, 30, 60)} <= set(keys))
        self.assertEqual([pose(*k) for k in reversed(keys)], rows[::-1])
        for i in views:
            for t in range(61):
                row = pose(i, t)
                self.assertEqual(row.keys(), rows[0].keys())
                self.assertEqual(row, json.loads(json.dumps(row, allow_nan=False)))
                self.assertTrue(0 <= row['u'] <= 1)
                for key, value in row.items():
                    if key in ('road', 'spring', 'force', 'damper', 'up'):
                        self.assertEqual(len(value), 4)
                        self.assertTrue(all(isinstance(n, (int, float)) for n in value))
                    else:
                        self.assertIsInstance(value, (int, float))
        for key in ((1, 0), (60, 30), (71, 0), (4, -1), (5, 61), (5, 10.5)):
            with self.assertRaises(ValueError):
                pose(*key)

    def test_shared_clocks_preserve_joins(self):
        for a, b in ((5, 8), (10, 15), (16, 17), (18, 19), (20, 22),
                     (24, 27), (30, 31), (33, 34), (36, 43), (45, 48), (49, 50),
                     (53, 55), (57, 59), (61, 62), (63, 66), (67, 68), (69, 70)):
            for i in range(a, b):
                with self.subTest(i=i):
                    self.assertEqual(state(pose(i, 60)), state(pose(i+1, 0)))

    def test_hide_only_renderers_and_reprise_same_pose(self):
        for t in range(61):
            shown, hidden = state(pose(2, t)), state(pose(3, t))
            self.assertFalse(shown.pop('hideWheels'))
            self.assertTrue(hidden.pop('hideWheels'))
            self.assertEqual(shown, hidden)
        self.assertEqual(state(pose(3, 60)), state(pose(4, 0)))
        for i in (8, 15, 52, 68):
            self.assertEqual(state(pose(i, 60)), state(pose(2, 60)))
        pose(2, 60)['road'][1] = 0.
        self.assertEqual(pose(2, 60)['road'], [0., .08, 0., 0.])

    def test_first_contact_then_roll_and_full_width_comparison(self):
        flat = pose(11, 59)
        hit = pose(11, 60)
        self.assertEqual(flat['road'], [0.]*4)
        self.assertEqual(hit['road'], [0., .08, 0., 0.])
        self.assertEqual(hit['stepZ'], 1.3)
        self.assertAlmostEqual(hit['spring'][1] - flat['spring'][1], .08)
        self.assertEqual(hit['force'], [2943, 4863, 2943, 2943])
        self.assertEqual(hit['bank'], 0.)
        self.assertEqual(state(hit), state(pose(14, 60)))
        self.assertGreater(pose(15, 60)['bank'], 0.)
        self.assertEqual(pose(16, 60)['road'], [.08, .08, 0., 0.])
        self.assertTrue(all(pose(17, t)['bank'] == 0 for t in range(61)))
        self.assertGreater(pose(17, 60)['pitch'], 0.)

    def test_damping_direction_and_same_free_decay_interval(self):
        for i, damped in ((19, False), (22, True)):
            frames = list(sample(damped=damped))
            for t in range(0, 61, 4):
                seconds, road, body, pairs = frames[105 + t*5//4]
                r = pose(i, t)
                self.assertEqual(r['road'], road)
                self.assertAlmostEqual(r['travel'], seconds*2)
                self.assertEqual(r['bank'], body.bank)
                self.assertEqual(r['force'], [f for _, f in pairs])
        for t in range(61):
            bare, damped = pose(19, t), pose(22, t)
            self.assertEqual(bare['travel'], damped['travel'])
            self.assertEqual(bare['damper'], [0.]*4)
            r = pose(21, t)
            for v, f in zip(r['up'], r['damper'], strict=True):
                self.assertAlmostEqual(f, -2500*v)
        self.assertLess(pose(21, 5)['damper'][1], 0)
        self.assertGreater(pose(21, 15)['damper'][1], 0)
        self.assertGreater(abs(pose(19, 52)['bank']), 100*abs(pose(22, 52)['bank']))

    def test_curved_contact_precedes_ray(self):
        first = pose(25, 30)
        self.assertAlmostEqual(hypot(first['z'], RADIUS-.08), RADIUS)
        self.assertEqual(first['circle'], 0)
        self.assertGreater(pose(26, 60)['circle'], 0)
        self.assertEqual(pose(27, 19)['ray'], 0)
        self.assertEqual(pose(27, 20)['z'], 0)
        self.assertEqual(pose(27, 20)['ray'], .08)
        self.assertAlmostEqual(pose(27, 60)['circle'], .08)

    def test_stationary_spin_and_one_second_replay(self):
        for i in (28, 29):
            self.assertEqual(pose(i, 60)['spin'], tau)
            self.assertEqual(pose(i, 60)['travel'], 0)
        self.assertEqual(pose(30, 60)['rolling'], 2)
        self.assertEqual(pose(31, 60)['spin'], 6*tau)
        for t in range(61):
            self.assertEqual(state(pose(32, t)), state(pose(33, t)))
        self.assertEqual(pose(34, 60)['rolling'], 12)
        self.assertEqual(pose(34, 60)['travel'], 10)

    def test_slip_peak_and_independent_aids(self):
        self.assertEqual(pose(41, 60)['angle'], radians(8))
        self.assertEqual(pose(41, 60)['lateral'], 1)
        self.assertEqual(pose(43, 60)['angle'], radians(16))
        self.assertAlmostEqual(pose(43, 60)['lateral'], .6)
        self.assertEqual(pose(46, 60)['assistBank'], radians(15))
        self.assertEqual(pose(48, 60)['bank'], radians(15))
        self.assertEqual(pose(48, 60)['assistBank'], radians(5))
        self.assertEqual(pose(49, 0)['speed'], 10)
        self.assertEqual(pose(49, 60)['assistSpeed'], 6)
        self.assertEqual(pose(50, 60)['speed'], 6)
        self.assertEqual(pose(49, 60)['assistTravel'], 8.)
        self.assertEqual(pose(50, 60)['travel'], 14.)
        self.assertEqual(pose(50, 60)['assistTravel'], 15.)
        for i in (49,50):
            for tick in range(1,61):
                a,b = pose(i,tick-1),pose(i,tick)
                for dist,speed in [('travel','speed'),('assistTravel','assistSpeed')]:
                    self.assertAlmostEqual(60*(b[dist]-a[dist]),(a[speed]+b[speed])/2)
        self.assertEqual(pose(50, 60)['assistSpeed'], 8)

    def test_tire_contact_and_two_release_lengths(self):
        self.assertEqual(pose(57, 60)['contacts'], 1)
        self.assertEqual(pose(59, 60)['contacts'], 5)
        self.assertAlmostEqual(pose(59, 60)['hub'], RADIUS-.05)
        self.assertEqual(pose(55, 60)['beam'], .95)
        for i, length, rest, load in ((61, .95, 1., 1000), (62, 1., 1., 0),
                                      (65, .75, .9, 3000), (66, .9, .9, 0),
                                      (69, .75, .9, 3000), (70, .9, .9, 0)):
            r = pose(i, 60)
            self.assertEqual((r['beam'], r['rest'], r['load']), (length, rest, load))
        self.assertEqual(pose(63, 36)['rest'], 1.)
        self.assertLess(pose(63, 37)['rest'], 1.)
        self.assertEqual(pose(70, 60)['bank'], pose(68, 60)['bank'])


if __name__ == '__main__':
    unittest.main()
