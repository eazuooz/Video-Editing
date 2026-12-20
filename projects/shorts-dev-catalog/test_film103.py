"""CPU-only tests of the sky film contract. No captures, model jobs or file writes."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import film103 as f
import test_cue103 as fixture


class FilmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs = fixture.fixture()
        cls.limits = inputs[-1]
        cls.job, cls.rows = f.cue.build(*inputs)
        cls.pilot = list(f.score103.pilot())
        cls.log = f.read(f.ROOT/(f.lock.STEM+'-check.json'))
        cls.hashes = {f'{i:05}.png':e['sha256'] for i,e in enumerate(cls.log['checks'])}

    def test_review_binds_audio_clock_and_all_55_lines(self):
        keys = dict(plan='script', voice='audio', audit='blind', scoreSha='poses')
        job = dict(self.job, **keys)
        samples = sum(c['samples'] for c in job['cues'])
        gate = dict(keys,n=103,timing='hash',timingPath='index',samples=samples,holds=[],
                    reviewed=list(range(1,56)),listened=True,acceptedRaw=True,rate=24000)
        args = job, Path('index'), 'hash', samples
        f.check_gate(gate,*args)
        for key,bad in dict(n=100, voice='old', audit='stale', plan='other', scoreSha='bad',
                            timing='stale', timingPath='old', holds=[1], listened=False,
                            acceptedRaw=False, rate=44100, samples=samples+1, gameFrames=632,
                            reviewed=list(range(1,55))).items():
            with self.subTest(field=key), self.assertRaises(ValueError):
                f.check_gate(dict(gate,**{key:bad}),*args)
        with patch.dict(job['cues'][0],samples=1), self.assertRaises(ValueError):
            f.check_gate(gate,*args)

    def test_clock_every_output_frame_and_bad_references(self):
        f.check_clock(self.job,self.rows,self.limits)
        for i,k,bad in [(4,'start',0),(54,'sourceOffset',2),(55,'sourceOffset',0),
                        (55,'scale','1/1000'),(2,'sourcePts',[]),(3,'silence',0),(3,'views',[])]:
            with self.subTest(i=i,k=k), patch.dict(self.job['cues'][i-1],{k:bad}), self.assertRaises(ValueError):
                f.check_clock(self.job,self.rows,self.limits)
        c = self.job['cues'][5]
        altered = copy.deepcopy(c['views'])
        altered[0][2] += 1
        with patch.dict(c,views=altered),self.assertRaises(ValueError):
            f.check_clock(self.job,self.rows,self.limits)
        with patch.dict(self.rows[-1],height=70),self.assertRaises(ValueError):
            f.check_clock(self.job,self.rows,self.limits)

    def test_partition_matches_reviewed_exposures(self):
        missing, sources = f.partition(self.rows,self.pilot,self.hashes)
        self.assertEqual((len(sources),len(missing)), (1971,1349))
        self.assertEqual(len({f.signature(r) for r in missing}),len(missing))
        self.assertFalse(any(r['view']==4 for r in missing))
        exact = aliases = 0
        for row,(origin,j) in zip(self.rows,sources,strict=True):
            exposed = (self.pilot if origin == 'pilot' else missing)[j]
            self.assertEqual(f.signature(row),f.signature(exposed))
            exact += origin == 'pilot' and row == exposed
            aliases += row != exposed
        self.assertEqual((exact,aliases), (155,467))

    def test_unchanged_section_has_equal_pilot_pixels(self):
        for i in f.cue.HOLDS:
            self.assertEqual(len({f.signature(f.score103.pose(i,t)) for t in range(61)}),1)
            self.assertEqual(len({p['sha256'] for p in self.log['checks'] if p['pose']['id']==i}),1)
        for i in (4,8,11,19,27,32,34,37,41,42,44,48,49,51,52):
            self.assertNotEqual(f.signature(f.score103.pose(i,0)),f.signature(f.score103.pose(i,60)))
        changed = dict(self.hashes)
        changed['00000.png'] = 'wrong'
        with self.assertRaises(ValueError):
            f.partition(self.rows,self.pilot,changed)
        with self.assertRaises(ValueError):
            f.signature(dict(self.rows[0],phase=.8))

    def test_swatch_steps_do_not_share_a_reveal(self):
        for i in range(27,31):
            poses = [f.score103.pose(i,t) for t in range(61)]
            self.assertEqual(len({f.signature(r) for r in poses}),9)
            self.assertEqual([r['count'] for r in poses[::15]],
                             [8*(i-27)+j for j in range(0,9,2)])
        self.assertNotEqual(f.signature(f.score103.pose(23,30)),f.signature(f.score103.pose(24,30)))

    def test_camera_data_and_batch_content_key(self):
        rows = [f.score103.pose(i,30) for i in [4,23,28,35,42,48]]
        rec = dict(inputs=self.log['config'])
        folder,cfg,buf = f.batch_spec(rec,rows)
        self.assertEqual(f.cue.digest(buf),cfg['score'])
        self.assertEqual(cfg['count'],len(rows))
        self.assertEqual(cfg['unity']['SkyLab103.cs'],f.CAMERA)
        self.assertEqual(cfg['unity']['SectionLab103.cs'],f.SECTION)
        self.assertRegex(folder.name,r'^sky103-[a-f0-9]{16}$')
        for row,line in zip(rows,buf.splitlines(),strict=True):
            entry = json.loads(line)
            self.assertEqual(entry.pop('sky')['height'],row['height'])
            self.assertEqual(entry,row)
        self.assertNotEqual(folder,f.batch_spec(rec,list(reversed(rows)))[0])
        edited = dict(inputs=dict(rec['inputs'],camera='changed'))
        self.assertNotEqual(folder,f.batch_spec(edited,rows)[0])

    def test_all_pilot_probes_match_real_geometry(self):
        self.assertEqual(len(self.log['checks']),193)
        self.assertEqual(sum(len(d['checks']) for d in self.log['checks']),425)
        for p,record in zip(self.pilot,self.log['checks'],strict=True):
            self.assertEqual(p,record['pose'])
            f.verify_probes(p,record['checks'])
        for i,xy in [(85,(909,644)),(149,(540,704)),(191,(540,444))]:
            self.assertEqual(tuple(self.log['checks'][i]['checks'][-1][:2]),xy)

    def test_colour_error_threshold_missing_measurement_and_swapped_panel(self):
        row = self.log['checks'][149]
        tests = copy.deepcopy(row['checks'])
        last = tests[-1]
        last[2][0] += 2
        last[4] = 2
        f.verify_probes(row['pose'],tests)
        for offset in (0,1,3,4):
            bad = copy.deepcopy(tests)
            bad[-1][offset] = [1,2,3] if offset == 3 else 0
            with self.assertRaises(ValueError):
                f.verify_probes(row['pose'],bad)
        last[2][0] += 1
        last[4] = 3
        with self.assertRaises(ValueError):
            f.verify_probes(row['pose'],tests)
        with self.assertRaises(ValueError):
            f.verify_probes(row['pose'],tests[:-1])


if __name__ == '__main__':
    unittest.main()
