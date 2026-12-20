"""Fast in-memory checks for the mail van driver. No capture or output files."""
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import film100 as film
import score100


def trace(rows):
    output = [','.join(film.HEADER)]
    for j, row in enumerate(rows):
        for panel in (0, 1):
            fields = [j, row['id'], row['view'], row['tick'], panel]
            fields += [80+j, 80+540*panel]*3
            output.append(','.join(map(str, fields)))
    return '\n'.join(output)+'\n'


class CaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [score100.pose(i, tick) for i in score100.VIEWS
                    for tick in ([30] if i in film.cue.HOLDS else range(61))]
        cls.pilot = score100.pilot_rows()
        cls.hashes = {f'{j:05}.png': film.signature(r) for j, r in enumerate(cls.pilot)}

    def test_review_gate_binds_every_input(self):
        common = dict(plan='plan', voice='voice', audit='audit', scoreSha='score')
        job = dict(common, cues=[dict(samples=4800) for _ in range(70)])
        gate = dict(common, n=100, holds=[], reviewed=list(range(1, 71)),
                    timing='match', timingPath='clock', samples=336000, rate=24000)
        args = job, Path('clock'), 'match', 336000
        film.check_gate(gate, *args)
        for key, bad in dict(n=99, holds=[32], reviewed=list(range(1, 70)), plan='old',
                             timingPath='stale', samples=336001, timing='old', audit='old',
                             scoreSha='old', voice='old', rate=16000).items():
            with self.subTest(field=key), self.assertRaises(ValueError):
                film.check_gate(dict(gate, **{key: bad}), *args)
        job['cues'][5]['samples'] += 1
        with self.assertRaises(ValueError):
            film.check_gate(gate, *args)

    def test_all_clock_indices(self):
        cues = []
        ix = 0
        for i, view in score100.VIEWS.items():
            held = i in film.cue.HOLDS
            ticks = [30] if held else list(range(61))
            edges = dict(motion=[[0, 30]] if held else [[0, 0], [60, 60]])
            views = [[f'D{view}', f, ix+f] for f in range(len(ticks))]
            cues.append(dict(id=i, shot=f'D{view}', count=len(ticks), edges=edges,
                             clockFrames=ticks, views=views))
            ix += len(ticks)
        job = dict(nativeImages=ix, engineFrames=ix, cues=cues)
        film.check_clock(job, self.rows)
        cues[1]['views'][0][2] = 0  # same tick and camera, different wheel visibility
        with self.assertRaises(ValueError):
            film.check_clock(job, self.rows)

    def test_exact_pilots_and_stationary_markers(self):
        missing, sources = film.partition(self.rows, self.pilot, self.hashes)
        self.assertEqual(len(sources), 3242)
        self.assertEqual(len(missing), 2884)
        self.assertEqual(len(set(map(film.signature, missing))), len(missing))
        exact = aliases = 0
        for row, (origin, j) in zip(self.rows, sources, strict=True):
            exposed = (self.pilot if origin == 'pilot' else missing)[j]
            self.assertEqual(film.signature(row), film.signature(exposed))
            exact += origin == 'pilot' and row == exposed
            aliases += row != exposed
        self.assertEqual((exact, aliases), (221, 137))

    def test_saturation_boundaries_and_reveals(self):
        def sig(i, t):
            return film.signature(score100.pose(i, t))
        for i, t in [(6, 42), (25, 42), (36, 40), (39, 35)]:
            self.assertNotEqual(sig(i, t-1), sig(i, t))
            self.assertEqual(sig(i, t), sig(i, 60))
        for lo, hi in [(0, 16), (17, 32), (33, 48), (49, 60)]:
            self.assertEqual(sig(7, lo), sig(7, hi))
            if lo:
                self.assertNotEqual(sig(7, lo-1), sig(7, lo))
        for i in (53, 54, 57, 59, 64, 65):
            self.assertNotEqual(sig(i, 59), sig(i, 60))
        row = score100.pose(39, 60)
        self.assertNotEqual(sig(39, 35), film.signature(dict(row, lateral=.01)))

    def test_mismatch_is_not_a_cache_hit(self):
        rows = [score100.pose(7, t) for t in (0, 15)]
        with self.assertRaises(ValueError):
            film.partition(rows, rows, {'00000.png': 'a', '00001.png': 'b'})
        with self.assertRaises(ValueError):
            film.partition([dict(rows[0], lift=2)], rows[:1], {'00000.png': 'a'})

    def test_batch_identity_depends_on_exposures_and_camera_inputs(self):
        record = dict(inputs=dict(source=film.SOURCE, shader='s'))
        folder, cfg, body = film.batch_spec(record, self.rows[:2])
        self.assertEqual(folder.parent, film.W)
        self.assertRegex(folder.name, r'^van100-[0-9a-f]{16}$')
        self.assertEqual(cfg['score'], film.native.digest(body))
        self.assertEqual(list(map(json.loads, body.splitlines())), self.rows[:2])
        self.assertNotEqual(folder, film.batch_spec(record, self.rows[:1])[0])
        record['inputs']['shader'] = 'changed'
        self.assertNotEqual(folder, film.batch_spec(record, self.rows[:2])[0])

    def test_trace_pairs_and_marker_safety(self):
        rows = self.rows[:2]
        data = trace(rows)
        panels, margin = film.read_trace(io.StringIO(data), rows)
        self.assertEqual((len(panels), margin), (4, 80))
        for bad in (data.replace('80,80,', 'nan,80,', 1), data.replace('80,620', '80,545'),
                    data.replace('0,2,1,0,0,', '0,2,1,4,0,'), data+data,
                    '\n'.join(data.splitlines()[:-1])):
            with self.assertRaises(ValueError):
                film.read_trace(io.StringIO(bad), rows)

    def test_assembly_retags_only_frame_and_tick(self):
        pilot = [score100.pose(6, 60)]
        missing = [score100.pose(6, 41)]
        rows = missing+[score100.pose(6, 42)]+pilot
        batch = film.W/'van100-test'
        record = dict(frames={'00000.png': 'p'}, trace='trace')
        cfg = dict(engine=dict(version='test'))
        written = {}

        def fake_open(path, **kwargs):
            return io.StringIO(trace(pilot if path.parent == film.lock.folder else missing))

        def remember(path, data, digest):
            written[path.name] = data

        with (patch.object(Path, 'open', fake_open), patch.object(Path, 'mkdir'),
              patch.object(Path, 'glob', return_value=rows),
              patch.object(Path, 'read_bytes', return_value=b'png'),
              patch.object(film, 'validate_batch', return_value=({'00000.png': 'b'}, 'logged')),
              patch.object(film, 'put', side_effect=remember),
              patch.object(film.lock, 'once'), patch.object(film, 'sha', return_value='trace'),
              patch('builtins.print')):
            dest, proof = film.assemble(
                dict(scoreSha='score', engineFrames=15), rows, record,
                dict(pilot='pilot', voiceGate='trace', timing='timing'), pilot, missing,
                [('batch', 0), ('pilot', 0), ('pilot', 0)], batch, cfg)
        self.assertEqual(dest.parent, film.ROOT)
        self.assertEqual(Path(proof['folder']).parent, film.W)
        self.assertEqual(proof['identicalPilots'], [0])
        self.assertEqual(proof['sourceRows'][1], ['pilot', 0, 60])
        self.assertEqual(list(proof['hashes'].values()), ['b', 'p', 'p'])
        self.assertEqual(proof['config']['score'], 'score')
        panels, _ = film.read_trace(io.StringIO(written['trace.csv'].decode()), rows)
        self.assertEqual(panels[2][3], '42')
        self.assertEqual(panels[2][4:], panels[4][4:])

    def test_unreviewed_run_never_acquires_worker(self):
        with patch.object(Path, 'is_file', return_value=False), patch.object(film, 'guard') as guard:
            with self.assertRaises(FileNotFoundError):
                film.run()
        guard.assert_not_called()


if __name__ == '__main__':
    unittest.main()
