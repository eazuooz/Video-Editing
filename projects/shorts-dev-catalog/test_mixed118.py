"""Synthetic samples and in-memory records only. Never claim resources or run ASR."""
from copy import deepcopy
from itertools import groupby
from pathlib import Path
from unittest.mock import MagicMock, patch
import unittest

import numpy as np

import mixed118 as m


def fixture():
    n = 118
    plan = m.read(m.P/f'plans/{n}.json')
    job = dict(n=n, plan=m.PLAN, voice='v', audit='a', shots=[], cues=[])
    size = 38402
    for i, (name, block) in enumerate(groupby(plan['lines'], key=lambda x:x['shot'])):
        key = f's{i+1:02}'
        start, stop, ids = i*size, (i+1)*size, []
        for j, line in enumerate(block):
            k = line['id']
            ids.append(k)
            pos = start+4800*j
            job['cues'].append(dict(id=k, ko='가나다라마바사'[j], take=key, shot=name,
                                    start48=pos, end48=pos+2400))
        job['shots'].append(dict(id=key, shot=name, start48=start, end48=stop, cues=ids,
                                 start=m.frame(start), count=m.frame(stop)-m.frame(start)))
    job.update(samples48=stop, frames=m.frame(stop))
    return job


def records(job):
    rows = [dict(r, audio='h', voiceOverResidual=7.) for r in m.spans(job)]
    summaries, files = [], {}
    for r in rows:
        words = [dict(text=job['cues'][k-1]['ko'], timestamp=[j/10, (2*j+1)/20])
                 for j,k in enumerate(r['cues'])]
        text = ' '.join(w['text'] for w in words)
        files[r['scene']+'.json'] = dict(scene=r['scene'], text=text, words=words, audio_sha256='h')
        summaries.append(dict(scene=r['scene'], expected='', recognized=text, audio_sha256='h',
                              acousticChecks=dict(sampleRate=24000, duration=r['samples']/24000,
                                                  endingHeuristicPassed=True)))
    files['mix.asr-review.json'] = dict(scenes=summaries, complete=True, sceneCount=len(rows))
    joins = [dict(before=a['take'], after=b['take'], flag=False) for a,b in zip(rows, rows[1:])]
    return rows, files, dict(joins=joins, review=[])


def review(job, rows, files, stats):
    meta = dict(manifest='m', runner='r', model='k', decoded='d')
    with patch.object(m, 'canonical', lambda p:p), patch.object(m, 'sha', return_value='h'), \
            patch.object(m, 'read', lambda p:files[p.name]):
        return m.report(Path('mock'), job, meta, {}, rows, stats)


class Mixed(unittest.TestCase):
    def test_native_clock_and_no_prompts(self):
        count, lines = 18, 67
        job = fixture()
        rows = m.spans(job)
        self.assertEqual(len(rows), count)
        self.assertEqual(rows[1]['startSample'], 19201)
        self.assertEqual(rows[-1]['endSample']*2, job['samples48'])
        self.assertNotEqual(job['frames']*800, job['samples48'])
        self.assertEqual([k for row in rows for k in row['cues']], list(range(1, lines+1)))
        script, cfg = m.mix103.blind(Path('example'), range(1,count+1))
        self.assertTrue(all(r['lines'] == [''] for r in script['scenes']))
        self.assertEqual([r['id'] for r in script['scenes']], [r['scene'] for r in rows])
        self.assertEqual(cfg['tts']['filenameStem'], 'mix')
        for k, value in [('start48',2), ('end48',38401), ('id','s04'), ('cues',[5])]:
            bad = deepcopy(job)
            bad['shots'][0][k] = value
            with self.assertRaises(ValueError):
                m.spans(bad)

    def test_skribbl_inputs_only(self):
        self.assertEqual(m.sha(m.P/'plans/118.json'), m.PLAN)
        self.assertEqual(m.sha(m.cut.LISTEN), m.sound.LISTEN)
        self.assertEqual([k for k,v in m.SOURCE.items() if m.sha(m.P/k) != v], [])
        job = fixture()
        for change in (dict(n=117), dict(plan='wrong'), dict(frames=job['frames']+1)):
            with self.assertRaises(ValueError):
                m.spans(dict(job, **change))

    def test_missing_mix_scenes_or_joins(self):
        job = fixture()
        rows, files, stats = records(job)
        with self.assertRaises(ValueError):
            review(job, rows[:-1], files, stats)
        stats['joins'][-1] = stats['joins'][0]
        with self.assertRaises(ValueError):
            review(job, rows, files, stats)
        stats['joins'].pop()
        with self.assertRaises(ValueError):
            review(job, rows, files, stats)

    def test_identity(self):
        job = fixture()
        proof = dict(n=118, plan=job['plan'], frames=job['frames'], samples48=job['samples48'],
                     inputs='i', encoded='e', files={'clean.mp4':'a','captioned.mp4':'b'},
                     localReviewOnly=True, humanApproved=False, publicUseConfirmed=False, registered=False)
        m.identity(proof, job, 'e', 'i')
        for k, v in [('files',{'clean.mp4':'a'}), ('inputs','wrong'), ('samples48',0), ('n',116),
                     ('publicUseConfirmed',True), ('encoded','d')]:
            with self.assertRaises(ValueError):
                m.identity(dict(proof, **{k:v}), job, 'e', 'i')

    def test_exact_selection_including_edited_asr(self):
        job = fixture()
        pin = m.cut.PIN
        chosen, audit = [], []
        for shot in job['shots']:
            shot['sha256'] = 'v'+shot['id']
            shot['file'] = f"native/{shot['id']}.wav"
            row = dict(id=shot['id'], shot=shot['shot'])
            chosen.append(dict(row, file=shot['file'], samples=38402, sha256=shot['sha256']))
            audit.append(dict(row, samples48=38402, asrSha='words'))
        lines = list(range(1,68))
        origins = {s['id']:m.sound.NATIVE for s in chosen}
        job['gate'] = dict(n=118, plan=job['plan'], listen=pin, reviewed=lines, listened=True,
                           acceptedRaw=True, holds=[], humanApproved=False)
        files = {'selected.json':dict(n=118, items=chosen, origins=origins),
                 'audit.json':dict(n=118, items=audit, plan=job['plan'], listen=pin, mapped=lines),
                 'listening.json':job['gate']}
        for key, path in [('voice','selected.json'), ('audit','audit.json')]:
            job['gate'][key] = job[key] = m.digest(m.cut.encode(files[path]))
        def hash_for(path):
            return 'words' if path.name.endswith('-words.json') else pin
        with patch.object(m, 'canonical', lambda p:p), patch.object(m, 'read', lambda p:files[p.name]), \
                patch.object(m, 'sha', hash_for), patch.object(m.sound, 'VOICE', job['voice']), \
                patch.object(m.sound, 'AUDIT', job['audit']):
            m.selection(Path('mock'), job)
            with patch.object(m, 'sha', lambda p:'bad' if p.name == 's07-words.json' else hash_for(p)):
                with self.assertRaises(ValueError):
                    m.selection(Path('mock'), job)
            item = job['shots'][0]
            item['file'] = 'native/s02.wav'
            with self.assertRaises(ValueError):
                m.selection(Path('mock'), job)
            item['file'] = 'native/s01.wav'
            job['gate']['acceptedRaw'] = False
            with self.assertRaises(ValueError):
                m.selection(Path('mock'), job)
            job['gate']['acceptedRaw'] = True
            origins['s12'] = 'other'
            job['voice'] = job['gate']['voice'] = m.digest(m.cut.encode(files['selected.json']))
            with patch.object(m.sound, 'VOICE', job['voice']), self.assertRaises(ValueError):
                m.selection(Path('mock'), job)
            origins['s12'] = m.sound.NATIVE
            job['voice'] = job['gate']['voice'] = m.sound.VOICE
            chosen[0]['sha256'] = 'earlier recording'
            with self.assertRaises(ValueError):
                m.selection(Path('mock'), job)

    def test_flags_on_passages_and_physical_joins(self):
        job = fixture()
        rows, files, stats = records(job)
        result = review(job, rows, files, stats)
        self.assertTrue(result['allBoundaries'])
        self.assertFalse(result['accepted'] or result['listenAgain'] or result['humanListening'])
        self.assertTrue(all(c['delta48'] == [0,0] for r in result['records'] for c in r['matches']))
        stats['joins'][0]['flag'] = True
        stats['review'] = [dict(take='s03')]
        rows[3]['voiceOverResidual'] = 0
        files['mix.asr-review.json']['scenes'][4]['acousticChecks']['endingHeuristicPassed'] = False
        result = review(job, rows, files, stats)
        self.assertEqual(result['listenAgain'], [k for row in rows[:5] for k in row['cues']])
        self.assertEqual(result['records'][3]['holds'], ['voiceBelowResidual'])
        self.assertEqual(result['records'][4]['holds'], ['tail'])

    def test_no_copy_of_prior_word_edits(self):
        j = fixture()
        for field in (dict(timestamp=[0,0]), dict(score=.79), dict(text='낙서')):
            rows, files, stats = records(j)
            files['m007.json']['words'][0].update(field)
            if 'text' in field:
                files['m007.json']['text'] = field['text']
                files['mix.asr-review.json']['scenes'][6]['recognized'] = field['text']
            result = review(j, rows, files, stats)
            self.assertFalse(result['allBoundaries'])
            self.assertTrue(result['records'][6]['holds'])
            self.assertEqual(result['listenAgain'], rows[6]['cues'])
            self.assertFalse(result['accepted'])

    def test_local_levels_and_displaced_voice(self):
        job = fixture()
        raw = np.random.default_rng(7).integers(-3500, 3500, job['samples48'], dtype='<i2')
        mixed = raw.copy()
        mixed[:38402] //= 2
        rows, levels = m.measure(job, raw.tobytes(), m.for_asr(mixed.tobytes()))
        self.assertEqual((len(rows), len(levels['joins'])), (18,17))
        self.assertEqual([r['sample48'] for r in levels['joins'] if r['flag']], [38402])
        with self.assertRaises(ValueError):
            m.measure(job, raw.tobytes(), m.for_asr((-mixed).tobytes()))

    def test_existing_or_partial_job_never_starts_inference(self):
        a = MagicMock()
        files = [MagicMock() for _ in range(5)]
        target = MagicMock()
        with patch.object(m, 'paths', return_value=files), patch.object(m, 'canonical', return_value=target), \
                patch.object(m, 'sha', return_value='pin'), patch.object(m, 'process', return_value={'listenAgain':[25]}) as p, \
                patch.object(m.subprocess, 'run') as runner:
            target.is_file.return_value = False
            with self.assertRaises(ValueError):
                m.run(a, 'pin')
            files[3].exists.return_value = True
            with self.assertRaises(ValueError):
                m.run(a, 'pin', True)
            target.is_file.return_value = True
            self.assertEqual(m.run(a, 'pin', True), {'listenAgain':[25]})
            p.assert_called_once_with(a, a.inputs(), 'pin', files)
            a.resource.assert_not_called()
            runner.assert_not_called()

    def test_foreign_lease(self):
        a = MagicMock()
        a.owned.return_value = MagicMock(), dict(phase='asr', token='foreign')
        with self.assertRaises(ValueError):
            m.ownership(a, 'ours')


if __name__ == '__main__':
    unittest.main()
