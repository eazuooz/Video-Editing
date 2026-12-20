"""CPU-only tests. No project writes, media decoding, rendering or engine."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import checks126 as c
import crowd126 as model
import pilot126 as p
import score126 as score


def reading(row, frame, j):
    q = score.expected(row)
    lens = c.kind(row, j)
    # Synthetic telemetry isolates the checker. No raster data is generated.
    a = [10000]*24
    if not row['draw']:
        for tag in (1, 2, 3, 7, 9, 10, 11):
            a[tag] = 0
    if lens == 'desk':
        a[15] = 10000 if q['resident'] else 0
        a[18] = 10000 if row['step'] > 64 and not q['first'] else 0
    if lens == 'pair' and row['clock'] < 4:
        a[11] = 0
    if row['step'] == 0:
        a[17] = a[19] = a[20] = 0
    a[0] = 1080*540-sum(a[1:])
    queries, tests, hits = c.group(row['clock']) if row['view'] == 8 else (0, 0, 0)
    return dict(frame=frame, panel=j, state=q, kind=lens, visible=a, marks=c.marks(row, j),
                queries=queries, tests=tests, hits=hits, occupied=q['resident'] if lens == 'desk' else -1,
                spots=[30 if row['draw'] else 0]*4,
                **{k: row[k] for k in ('id', 'view', 'tick', 'clock')})


def timings():
    rows = ['iteration,mode,frequency,ticks,drawn,updates,x,z']
    for i in range(36):
        for slot in range(3):
            mode = (i+slot) % 3
            ticks = 100000 if i < 6 else (2000, 700, 1300)[mode]
            fields = ('both,1000000,{},4096,4096,32504,32501',
                      'hidden,1000000,{},0,4096,32504,32501',
                      'paused,1000000,{},4096,0,32500,32500')
            rows.append(str(i)+','+fields[mode].format(ticks))
    return '\n'.join(rows)


class CourierPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(score.pilot())
        cls.ids = {(r['id'], r['tick']): i for i, r in enumerate(cls.rows)}

    def test_inputs_and_no_engine(self):
        with patch.object(p, 'write_once', side_effect=AssertionError), \
             patch.object(p.subprocess, 'Popen', side_effect=AssertionError), \
             patch.object(p, 'reserve', side_effect=AssertionError):
            key, cfg, settings, data = p.prepare()
        self.assertRegex(key, r'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'], 142)
        self.assertEqual(len(score.KEYS), 36)
        self.assertTrue(set(score.KEYS) <= set(self.ids))
        self.assertEqual(len(cfg['unity']), 4)
        self.assertTrue(settings.endswith(b'Cone_1.fbx\n'))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual([json.loads(r) for r in data.splitlines()], self.rows)
        self.assertEqual(cfg['score'], p.digest(data))

    def test_cameras_across_full_cue_clocks(self):
        for i in score.VIEWS:
            for tick in range(61):
                row = score.pose(i, tick)
                for panel in range(2):
                    xy = c.marks(row, panel)
                    self.assertEqual(len(xy), 8)
                    for x, y in zip(xy[::2], xy[1::2]):
                        self.assertTrue(18 < x < 1062 and 18 < y < 522)
                    lens = c.kind(row, panel)
                    if lens == 'labels':
                        self.assertGreater(min(xy[1::2]), 110)
                    if lens == 'spread':
                        self.assertGreater(min(b-a for a, b in zip(xy[1::2], xy[3::2])), 65)
        # This inset magnifies relative distances. The physical view keeps
        # the second courier fixed and advances the observer by just 4 mm.
        a, b = score.pose(31, 0), score.pose(31, 60)
        self.assertEqual(c.marks(a, 0)[2:4], c.marks(b, 0)[2:4])
        self.assertAlmostEqual(c.marks(b, 0)[0]-c.marks(a, 0)[0], 1080*.004/8.1)
        self.assertEqual([c.marks(r, 1)[2] for r in (a, b)], [852, 708])

    def test_all_panels_and_boundary_pairs(self):
        checks, hashes = [], {}
        for frame, row in enumerate(self.rows):
            result, flags = c.assess(row, frame, [reading(row, frame, j) for j in (0, 1)])
            self.assertEqual(flags, [])
            checks.append(result)
            hashes[f'{frame:05}.png'] = str(row['clock']) if row['draw'] else 'invisible'
        comparisons = c.comparisons(self.ids, checks, hashes)
        self.assertEqual(comparisons['fetched'], [4096, 1024, 4096])
        self.assertEqual(comparisons['detectionDelayTicks'], 3)
        hashes[f'{self.ids[9,60]:05}.png'] = 'unexpected geometry'
        with self.assertRaises(ValueError):
            c.comparisons(self.ids, checks, hashes)

    def test_detect_bad_solver_occlusion_and_occupancy(self):
        row = score.pose(56, 60)
        logs = [reading(row, 7, j) for j in (0, 1)]
        for field in ('first', 'action', 'same', 'strided', 'resident'):
            broken = deepcopy(logs)
            broken[0]['state'][field] += 1
            with self.assertRaises(ValueError):
                c.assess(row, 7, broken)
        for field, bad in (('panel', 0), ('marks', [0]*8), ('occupied', 63), ('visible', [1]*24)):
            with self.assertRaises(ValueError):
                c.assess(row, 7, [logs[0], dict(logs[1], **{field: bad})])
        _, issues = c.assess(row, 7, [dict(logs[0], spots=[0]*4), logs[1]])
        self.assertTrue(issues)
        a = logs[1]['visible']
        a[0] += a[18]
        a[18] = 0
        self.assertTrue(c.assess(row, 7, logs)[1])

    def test_queries_follow_the_live_snapshot(self):
        for clock in (0, 40, 41, 42, 43, 47):
            work = model.survey(tuple(model.advance(x, clock) for x in c.FLEET))
            split = work['frozenSnapshotByPhase']
            self.assertEqual(c.group(clock), tuple(split[k][clock % 4] for k in
                                                    ('queries', 'candidates', 'withinRadius')))
            self.assertEqual(c.group(clock)[0], 1024)

    def test_cold_pass_proof_and_camera_axis(self):
        ref = model.report()
        lines = [','.join(map(str, sorted(ref['focus'][k]))) for k in ('candidates', 'neighbours')]
        for k in ('scattered', 'packed', 'strided'):
            info = ref['passes'][k]
            lines.append(f"{info['stateSha256']},{info['fills']},{info['dirtyEvictions']}")
        proof = '\n'.join(lines)
        self.assertEqual(c.solver(proof, '-1,180,4096')['state'], ref['passes']['packed']['stateSha256'])
        with self.assertRaises(ValueError):
            c.solver(proof, '0,180,4096')
        with self.assertRaises(ValueError):
            c.solver(proof.replace(',1024,', ',1025,'), '1,180,4096')

    def test_measured_intervals_exclude_warmup_and_preserve_order(self):
        samples = timings()
        result = c.timing(samples)
        self.assertEqual(result['medianMs'], dict(both=2, hidden=.7, paused=1.3))
        self.assertEqual([len(s) for s in result['samplesMs'].values()], [30]*3)
        self.assertTrue(result['includesOnePixelSync'])
        self.assertFalse(result['measuredGameFPS'])
        for bad in (samples.replace('32504', '32500'), samples.replace('paused', 'both'),
                    samples.replace('2000,4096', '0,4096'), samples.rsplit('\n', 1)[0]):
            with self.assertRaises(ValueError):
                c.timing(bad)

    def test_clean_workload_and_native_batch(self):
        shader, editor, solver, stage = [(p.P/(name+'.txt')).read_text('utf8') for name in p.staged]
        interval = editor.split('long start=Timer.GetTimestamp();')[1].split('long duration=')[0]
        for name in ('ReadPixels', 'EncodeToPNG', 'File.', 'JsonUtility', 'GetPixelData'):
            self.assertNotIn(name, interval)
        self.assertIn('WaitForCompletion()', interval)
        self.assertIn('Graphics.DrawProceduralNow(MeshTopology.Triangles,parts.count,N)', stage)
        self.assertIn('SV_InstanceID', shader)
        self.assertIn('Shader "Hidden/Yamyam/Couriers126"', shader)
        self.assertIn('Write(p.x)', solver)
        self.assertIn('if(!all.SequenceEqual(close))', solver)


if __name__ == '__main__':
    unittest.main()
