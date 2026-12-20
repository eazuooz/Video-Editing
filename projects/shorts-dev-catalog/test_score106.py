"""CPU only. Validate the existing training receipt and all pilot poses."""
from hashlib import sha256
import json
from math import cos, dist, radians, sin
from pathlib import Path
import unittest

import recovery106 as lab
from score106 import CUES, FPS, JOINT, VIEWS, pilot, pilot_rows, pose, scene


ROOT = Path(__file__).resolve().parent
DRAFT = json.loads((ROOT/'drafts/106-pilot.json').read_bytes())
PROOF = json.loads((ROOT/'trials/106-recovery.json').read_bytes())


class PlatformScore(unittest.TestCase):
    def test_inputs_and_seekable_pilot(self):
        self.assertEqual(PROOF['pins']['recovery106.py'], sha256((ROOT/'recovery106.py').read_bytes()).hexdigest())
        self.assertEqual(DRAFT['assetSelection']['choiceEvidence'], 'trials/106-recovery.json')
        self.assertEqual({l['id']: int(l['shot'][1:]) for l in DRAFT['lines']
                          if l['shot'].startswith('D')}, VIEWS)
        self.assertEqual({i: int(e['shot'][1:]) for e in DRAFT['experiments'] for i in e['cues']}, VIEWS)
        self.assertEqual(len(CUES), 14)
        rows = list(pilot())
        self.assertEqual(rows, pilot_rows())
        keys = [(r['id'], r['tick']) for r in rows]
        self.assertEqual(keys, sorted(set(keys)))
        self.assertTrue({(i, t) for i in VIEWS for t in (0, 30, 60)} <= set(keys))
        self.assertTrue({(46, 32), (46, 33), (49, 18), (49, 19), (49, 41), (49, 42)} <= set(keys))
        self.assertEqual([pose(*k) for k in reversed(keys)], rows[::-1])
        for row in rows:
            self.assertEqual(set(row), set(rows[0]))
            self.assertEqual(scene(row), json.loads(json.dumps(row, allow_nan=False)))
            for v in row.values():
                self.assertTrue(all(type(n) in (float, int) for n in (v if isinstance(v, list) else [v])))
        with self.assertRaises(ValueError):
            scene(dict(rows[0], left=[0.]))
        for args in ((1, 0), (35, 0), (56, 1), (63, 5), (3, -1), (4, 61),
                     (5, 1.2), (4, False), (4, 1, 0), (4, 10, 9)):
            with self.assertRaises(ValueError):
                pose(*args)

    def test_actual_frame_clock(self):
        self.assertEqual(FPS, 60)
        for i in VIEWS:
            for t in (0, 15, 30, 45, 60):
                full = pose(i, t)
                longer = pose(i, t*2, 120)
                self.assertEqual(longer['seconds'], 2*t/FPS)
                for k in full.keys()-{'tick', 'lastTick', 'seconds'}:
                    self.assertEqual(full[k], longer[k])
        for i in (6, 7, 11, 12, 15, 16, 17, 18, 19, 20, 21, 22, 24, 28, 31,
                  36, 37, 38, 39, 40, 41, 44, 45, 46, 47, 49, 50, 52, 53, 54, 59, 60, 61):
            a, b = pose(i, 60), pose(i+1, 0)
            for k in ('x', 'left', 'right', 'tilt', 'bodyY', 'bodyZ', 'hip', 'knee', 'foot', 'eye', 'aim'):
                self.assertEqual(a[k], b[k], (i, k))

    def test_pins_do_not_slide_off_the_supports(self):
        for i in VIEWS:
            for t in range(61):
                p = pose(i, t)
                if p['mode']:
                    continue
                for k in ('left', 'right', 'height', 'tilt', 'slot', 'sensor', 'goal', 'success',
                          'lookupL', 'lookupR', 'commandL', 'commandR', 'scanL', 'scanR'):
                    self.assertEqual(len(p[k]), p['count'])
                for j, deg in enumerate(p['tilt']):
                    angle = radians(deg)
                    slot = p['slot'][j]
                    self.assertAlmostEqual(slot*cos(angle), lab.WIDTH/2)
                    for side, key, scan in ((-1, 'left', 'scanL'), (1, 'right', 'scanR')):
                        height = p[key][j]
                        self.assertAlmostEqual(p['height'][j]+side*slot*sin(angle), height)
                        self.assertTrue(10 <= height <= 50)
                        self.assertTrue(0 <= p[scan][j] <= height)
                    self.assertLess(abs(p['x'][j]-p['aim'][0])+40, p['ortho'])
        self.assertEqual(pose(11, 30)['scanL'], [20.])
        self.assertEqual(pose(11, 60)['scanL'], [0.])
        self.assertEqual([pose(12, t)['left'][0] for t in (0, 30, 60)], [20, 25, 20])
        self.assertEqual([pose(14, 60)[k][0] for k in ('left', 'right')], [25, 45])

    def test_goals_and_training_example(self):
        self.assertEqual(pose(3, 0)['goal'], [0]*3)
        self.assertEqual(pose(5, 60)['success'], [1]*3)
        self.assertEqual(pose(62, 60)['goal'], [1, 2, 3])
        for j, (goal, cue, ticks) in enumerate(zip(lab.GOALS, (24, 28, 31), (60, 60, 30))):
            trace = next(q['trace'] for q in PROOF['results'][goal]['examples'] if q['start'] == [2, 6])
            for n, state in enumerate(trace):
                offset, tick = divmod(n*ticks, 60)
                for row, index in ((pose(cue+offset, tick), 0), (pose(4, 15*n), j),
                                   (pose(60+n//2, 30*(n%2)), j)):
                    for field, expected in state.items():
                        self.assertAlmostEqual(row[field][index], expected)
                    self.assertEqual(row['success'][index], int(n == len(trace)-1))
        solved = pose(20, 60)
        self.assertAlmostEqual(solved['qTarget'], solved['reward']-solved['cost'])
        self.assertAlmostEqual(solved['qNew'], .45*(12-1-.1*2))
        prev = pose(22, 60)
        self.assertAlmostEqual(prev['qNext'], solved['qNew'])
        self.assertAlmostEqual(prev['qNew'], .45*(-1.2+.92*solved['qNew']))
        self.assertEqual((prev['left'], prev['right']), ([25], [35]))

    def test_disturbance_shared_replay_clock(self):
        data = PROOF['disturbance']
        for t, field in ((40, 'before'), (60, 'after')):
            for k, expected in data[field].items():
                self.assertEqual(pose(36, t)[k], [expected]*2)
        for n in range(6):
            offset, tick = divmod(40*n, 60)
            row = pose(37+offset, tick)
            for j, name in enumerate(('fixed', 'measured')):
                trace = data[name]
                for k, value in trace[min(n, len(trace)-1)].items():
                    self.assertAlmostEqual(row[k][j], value)
        self.assertEqual(pose(37, 0)['lookupL'], [25, 15])
        self.assertEqual(pose(37, 0)['commandR'], [0, 5])
        self.assertEqual(pose(38, 60)['success'], [0, 0])
        self.assertEqual(pose(40, 20)['success'], [0, 1])
        self.assertEqual(pose(42, 60)['left'], [30, 40])

    def test_illustration_ground_and_rigid_legs(self):
        self.assertEqual(pose(43, 60)['mode'], 0)
        self.assertEqual(pose(46, 32)['contact'], [0]*4)
        self.assertEqual(pose(46, 33)['contact'], [1, 0, 1, 0])
        self.assertEqual(pose(46, 60)['contact'], [1]*4)
        for i in range(44, 56):
            prev = None
            for t in range(61):
                p = pose(i, t)
                self.assertEqual(p['mode'], 1)
                self.assertEqual(len(p['contact']), p['count']*4)
                self.assertEqual(len(p['foot']), p['count']*12)
                for k, grounded in enumerate(p['contact']):
                    xyz = slice(k*3, k*3+3)
                    hip, knee, foot = (p[key][xyz] for key in ('hip', 'knee', 'foot'))
                    self.assertAlmostEqual(dist(hip, knee), JOINT)
                    self.assertAlmostEqual(dist(knee, foot), JOINT)
                    self.assertGreaterEqual(min(hip[1], knee[1], foot[1]), 0.)
                    self.assertEqual(bool(grounded), foot[1] == 0.)
                    if prev and grounded and prev['contact'][k]:
                        self.assertAlmostEqual(dist(foot, prev['foot'][xyz]), 0.)
                for j, angle in enumerate(p['roll']):
                    a = radians(angle)
                    self.assertGreaterEqual(p['bodyY'][j]+1e-8, 14*abs(sin(a))+8*abs(cos(a)))
                prev = p

    def test_same_distance_different_contacts(self):
        self.assertEqual(pose(49, 15)['contact'][:4], [0, 1, 1, 0])
        self.assertEqual(pose(49, 45)['contact'][:4], [1, 0, 0, 1])
        for tick in range(61):
            jump = pose(49, tick)
            self.assertEqual(jump['contact'][4:], [int(not 18 < tick < 42)]*4)
            self.assertEqual(jump['foot'], pose(52, tick)['foot'])
            if tick:
                self.assertEqual(pose(52, tick)['prevFoot'], pose(52, tick-1)['foot'])
        self.assertAlmostEqual(pose(49, 30)['bodyY'][1], 26+981*.4**2/8)
        self.assertEqual(pose(51, 60)['travel'], [48, 48])
        self.assertEqual(pose(55, 60)['travel'], [48, 48])


if __name__ == '__main__':
    unittest.main()
