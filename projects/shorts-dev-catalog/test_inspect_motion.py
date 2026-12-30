"""Synthetic, in-memory motion checks. No capture, job, media file or model."""
from copy import deepcopy
from hashlib import sha256
from unittest import TestCase, main
from unittest.mock import Mock, patch

from PIL import Image

import inspect_motion as audit
import score117
import state_map119 as bodies
from test_pilot117 import trial


STARTS = dict(carry=5, stairs=34, levelBalls=32)


def probe_pair(cue, position):
    row, t = bodies.prep.scheduled(cue, position, STARTS)
    axis = lambda x=0, y=0: dict(x=x, y=y, z=0)
    piece = dict(p=axis(), q=dict(axis(), w=1), length=0)
    step = dict(pieces=[piece, dict(piece, p=axis(.25))], hits=[dict(point=axis(0,-.1))])
    archive = {r:{0:step, t:step} for r in (row['left'], row['right'])}
    cameras = [dict(frame=12, id=cue, tick=position, view=8, panel=j//2, column=j%2,
                    trial=row['right' if j%2 else 'left'], time=t, skin=False, background=j==1,
                    centre=axis(), right=axis(1), up=axis(0,1), width=1.35, ankle=[270,270],
                    centres=[270,270,370,270], contacts=[270,310], launch=[270,270]) for j in range(4)]
    rgb = Image.new('RGB', (1080,1080))
    for j in range(4):
        x, y = j%2*540+250, j//2*540+250
        rgb.paste((120,210,130), (x,y,x+40,y+40))
    return row, cameras, rgb, STARTS, archive


def rotor(row):
    logs = trial(0, row)
    rgb = Image.new('RGB', (1080,1080))
    for j, lane in enumerate(logs):
        rgb.paste((112,112,112), (j*540,0,j*540+120,1080))
        x, y = map(int, lane['tipXY'])
        rgb.putpixel((j*540+x,y), (255,220,49))
        for k, value in enumerate(lane['spotLuma']):
            channel = round(255*(1.055*value**(1/2.4)-.055))
            rgb.putpixel((540*j+110+k,810), (channel,)*3)
    rgb.putpixel((540,207), (255,218,106))
    rgb.putpixel((516,492), (149,83,60))
    return logs, rgb


class Motion(TestCase):
    def test_scope_and_failed_pulse_before_any_open(self):
        with patch.object(audit.shared, 'opened') as opened:
            for n in (True, 117., 118, 120):
                with self.assertRaises(ValueError):
                    audit.verify(n, '', '', pulse=Mock())
            with self.assertRaises(RuntimeError):
                audit.verify(117, '', '', pulse=Mock(side_effect=RuntimeError()))
            opened.assert_not_called()

    def test_lineage_and_strict_rows(self):
        path = Mock()
        for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":1e900}']:
            path.read_bytes.return_value = raw
            with self.assertRaises(ValueError):
                audit.lines(path, sha256(raw).hexdigest())
        raw = b'\xef\xbb\xbf{"a":1}\r\n{"a":2}\n'
        path.read_bytes.return_value = raw
        with self.assertRaises(ValueError):
            audit.lines(path, '0'*64)
        self.assertEqual(audit.lines(path, sha256(raw).hexdigest()), [{'a':1},{'a':2}])

    def test_rotor_checks_motion_and_display_separately(self):
        row = score117.pose(23,18)
        logs, rgb = rotor(row)
        data, flags = audit.shutter(0, row, logs, rgb)
        self.assertEqual(flags, [])
        self.assertEqual(len(data['lanes']), 2)
        x,y = map(int, logs[1]['tipXY'])
        rgb.putpixel((540+x,y), (0,0,0))
        self.assertIn('Inspect upper rotor marker', str(audit.shutter(0, row, logs, rgb)[1]))
        with self.assertRaises(ValueError):
            audit.shutter(0, row, logs[::-1], rgb)
        with self.assertRaises(ValueError):
            audit.shutter(0, row, [dict(logs[0], lane=False), logs[1]], rgb)

    def test_equal_length_crops_and_unequal_display(self):
        row = score117.pose(64,30)
        logs, rgb = rotor(row)
        self.assertEqual(audit.shutter(0, row, logs, rgb)[1], [])
        rgb.putpixel((550,590), (0,0,0))
        self.assertIn('Unequal 1/120', str(audit.shutter(0, row, logs, rgb)[1]))
        rgb.putpixel((270,810), (0,0,0))
        self.assertIn('Linear/display mismatch', str(audit.shutter(0, row, logs, rgb)[1]))

    def test_three_car_lanes_compare_all_six_sensor_strips(self):
        row = score117.pose(67, 10)
        logs = trial(16, row)
        image = Image.new('RGB', (1080,1080))
        report, flags = audit.shutter(16, row, logs, image)
        self.assertEqual(len(report['displayMaxDelta']), 6)
        self.assertIn('Linear/display mismatch', str(flags))
        self.assertIn('Wheel center', str(flags))
        for bad in (logs[1:], logs[::-1]):
            with self.assertRaises(ValueError):
                audit.shutter(16, row, bad, image)

    def test_actual_pickups_not_old_offset(self):
        for cue in (34,35,36):
            args = probe_pair(cue, 60)
            expected = bodies.prep.CORRECTED[cue][1]
            data, flags = audit.impact(12, *args)
            self.assertEqual((data['time'], data['exposures'], flags), (expected, [expected]*4, []))
            with self.assertRaises(ValueError):
                audit.impact(12, bodies.score.pose(cue,60), *args[1:])
        regular = probe_pair(37,30)
        self.assertEqual(audit.impact(12, *regular)[1], [])

    def test_lens_projection_and_contacts_cannot_drift(self):
        row, cameras, *rest = probe_pair(34,60)
        for change in (dict(centres=[270,270,370.1,270]), dict(contacts=[]), dict(ankle=[1,1]),
                       dict(launch=[270,275]), dict(width=1.31), dict(time=32), dict(column=True),
                       dict(background=False), dict(right=dict(x=-1,y=0,z=0))):
            changed = [cameras[0],dict(cameras[1],**change),*cameras[2:]]
            with self.assertRaises(ValueError, msg=change):
                audit.impact(12,row,changed,*rest)
        rest[0].paste((0,0,0),(540,540,1080,1080))
        self.assertIn('quadrant', str(audit.impact(12,row,cameras,*rest)[1]))

    def test_foot_corrected_projections_are_not_ball_probes(self):
        _, cameras, _, _, archive = probe_pair(34,60)
        for trial in archive.values():
            state = trial[33]
            trial[33] = dict(state, pieces=state['pieces']+[state['pieces'][0]]*11)
        for camera in cameras:
            camera.update(centres=camera['centres']+[270,270]*11,
                          knee=[270,270],shoulder=[270,270])
            del camera['ankle']
        audit.corrected_views(12,cameras,archive)
        cameras[3]['knee'] = [370,270]
        with self.assertRaises(ValueError):
            audit.corrected_views(12,cameras,archive)

    def test_replay_landmarks_survive_deduplication(self):
        original = [dict(pose=row,physicsTick=bodies.score.resolve(row,STARTS)) for row in bodies.score.pilot()]
        bank = bodies.cover(STARTS,original)
        def readings(rows):
            return [dict(frame=i, id=row['id'], view=row['view'], time=t, exposures=[t]*4)
                    for i,row in enumerate(rows) for t in [bodies.physics_tick(row,STARTS)]]
        checks = readings(bank['poses'])
        pilot = dict(checks=readings(list(bodies.score.pilot())))
        marks = audit.pickups(checks,pilot)
        self.assertEqual([m['physicsTick'] for m in marks], [6,33,48,55,35])
        for m in marks:
            k = bank['ticks'][str(m['cue'])].index(m['physicsTick'])
            self.assertEqual(bank['route'][str(m['cue'])][k], (m['source'],m['frame']))
            new, old = deepcopy(checks), deepcopy(pilot)
            (new if m['source']=='new' else old['checks'])[m['frame']]['exposures'][0] -= 1
            with self.assertRaises(ValueError):
                audit.pickups(new,old)


if __name__ == '__main__':
    main()
