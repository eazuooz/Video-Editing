"""Synthetic samples and in-memory records only. Never claim resources or run ASR."""
from copy import deepcopy
from itertools import groupby
from pathlib import Path
from unittest.mock import MagicMock, patch
import unittest

import numpy as np

import mixed119 as m


def fixture():
    n = 119
    plan = m.read(m.P/f'plans/{n}.json')
    job = dict(n=n, plan=m.PLAN, voice='v', audit='a', shots=[], cues=[], fps=60, rate=48000,
               paddingSamples=0, sourceAudio=False, humanApproved=False, localReviewOnly=True, pcmSha='samples')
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

    def test_tabs_inputs_only(self):
        self.assertEqual(m.sha(m.P/'plans/119.json'), m.PLAN)
        self.assertEqual(m.voice.PINS[119][0],m.PLAN)
        self.assertEqual(m.original.VOICE,m.P/'voice119.py')
        self.assertEqual(m.sound.RECEIPT,'trials/119-selected-listen-v1.json')
        self.assertIn('voice_cut119.py',m.PROGRAMS)
        self.assertFalse(any('118' in key for key in (*m.PROGRAMS,*m.SOURCE)))
        self.assertEqual([k for k,v in m.SOURCE.items() if m.sha(m.P/k) != v], [])
        job = fixture()
        for change in (dict(n=118),dict(n=119.0),dict(plan='wrong'),dict(frames=job['frames']+1),
                       dict(fps=30),dict(rate=24000),dict(paddingSamples=1),dict(sourceAudio=True),
                       dict(humanApproved=True),dict(localReviewOnly=False)):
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
        proof = dict(n=119, plan=job['plan'], frames=job['frames'], samples48=job['samples48'],
                     inputs='i', encoded='e', files={'clean.mp4':'a','captioned.mp4':'b'},
                     localReviewOnly=True, humanApproved=False, publicUseConfirmed=False, registered=False)
        m.identity(proof, job, 'e', 'i')
        for k, v in [('files',{'clean.mp4':'a'}), ('inputs','wrong'), ('samples48',0), ('n',116),
                     ('publicUseConfirmed',True), ('encoded','d')]:
            with self.assertRaises(ValueError):
                m.identity(dict(proof, **{k:v}), job, 'e', 'i')

    def test_exact_selection_including_edited_asr(self):
        job = fixture()
        pin = 'c'*64
        chosen, audit = [], []
        for shot in job['shots']:
            shot['sha256'] = 'v'+shot['id']
            shot['file'] = f"native/{shot['id']}.wav"
            row = dict(id=shot['id'], shot=shot['shot'])
            chosen.append(dict(row, file=shot['file'], samples=38402, sha256=shot['sha256']))
            audit.append(dict(row, samples48=38402, asrSha='words',blindAsrSha=shot['id']))
        lines = list(range(1,68))
        origins = {s['id']:'book' for s in chosen}
        evidence = dict(voice='book',firstSourceSHA={k:k for k in origins},heard={},
                        joins=[],pcmSha='samples',samples48=job['samples48'])
        book = {s['id']:deepcopy(s) for s in chosen}
        job['gate'] = dict(n=119, plan=job['plan'], listen=pin, reviewed=lines, listened=True,
                           acceptedRaw=True, holds=[], humanApproved=False)
        files = {'selected.json':dict(n=119, items=chosen, origins=origins),
                 'audit.json':dict(n=119, items=audit, plan=job['plan'], listen=pin, mapped=lines,
                                   wordChanges={},joins=[]),
                 'listening.json':job['gate']}
        for key, path in [('voice','selected.json'), ('audit','audit.json')]:
            job['gate'][key] = job[key] = m.digest(m.encode(files[path]))
        def hash_for(path):
            return 'words' if path.name.endswith('-words.json') else pin
        with patch.object(m, 'canonical', lambda p:p), patch.object(m, 'read', lambda p:files[p.name]), \
                patch.object(m,'sha',hash_for), patch.object(m.sound,'_takes',return_value=(book,evidence)):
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
            job['voice'] = job['gate']['voice'] = m.digest(m.encode(files['selected.json']))
            with self.assertRaises(ValueError):
                m.selection(Path('mock'), job)
            origins['s12'] = 'book'
            job['voice'] = job['gate']['voice'] = m.digest(m.encode(files['selected.json']))
            evidence['pcmSha'] = 'replacement'
            with self.assertRaises(ValueError):
                m.selection(Path('mock'),job)
            evidence['pcmSha'] = 'samples'
            m.selection(Path('mock'),job)
            chosen[0]['sha256'] = 'earlier recording'
            job['voice'] = job['gate']['voice'] = m.digest(m.encode(files['selected.json']))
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
        a = MagicMock(n=119)
        files = [MagicMock() for _ in range(5)]
        target = MagicMock()
        with patch.object(m, 'paths', return_value=files), patch.object(m, 'canonical', return_value=target), \
                patch.object(m, 'sha', return_value='a'*64), patch.object(m, 'process', return_value={'listenAgain':[25]}) as p, \
                patch.object(m.subprocess, 'run') as runner:
            target.is_file.return_value = False
            with self.assertRaises(ValueError):
                m.run(a, 'a'*64)
            files[3].exists.return_value = True
            with self.assertRaises(ValueError):
                m.run(a, 'a'*64, True)
            target.is_file.return_value = True
            self.assertEqual(m.run(a, 'a'*64, True), {'listenAgain':[25]})
            p.assert_called_once_with(a, a.inputs(), 'a'*64, files)
            a.resource.assert_not_called()
            runner.assert_not_called()

    def test_wrong_episode_or_receipt_stops_before_loading(self):
        a = MagicMock(n=118)
        with self.assertRaises(ValueError):
            m.run(a,'d'*64,start=True)
        a.n=119
        with self.assertRaises(ValueError):
            m.run(a,'decoded',start=True)
        a.inputs.assert_not_called()
        a.resource.assert_not_called()

    def test_junction_normalization_and_edition_scope(self):
        job = fixture()
        pin = 'd'*64
        key = pin[:20]
        qa,media,dest = m.Q/'119'/('edition-'+key),m.A/'119'/key,m.W/('edition119-'+key)
        b = pin,None,job,None,None,qa,media,dest
        for paths in (b,(*b[:5],qa.resolve(),media.resolve(),dest.resolve())):
            self.assertEqual(m.paths(paths),(qa,dest,media,qa/'mix-readback',
                                           m.P/'voice-settings'/('119-final-'+key+'.json')))
        for index,bad in [(0,'e'*64),(5,m.Q/'118'/qa.name),(6,m.A/'118'/key),(7,m.W/('edition118-'+key))]:
            changed = list(b)
            changed[index] = bad
            with self.assertRaises(ValueError):
                m.paths(changed)

    def test_original_text_or_missing_words_cannot_pass(self):
        job = fixture()
        rows,files,stats = records(job)
        files['mix.asr-review.json']['scenes'][0]['expected'] = '탭스'
        with self.assertRaises(ValueError):
            review(job,rows,files,stats)
        files['mix.asr-review.json']['scenes'][0]['expected'] = ''
        files['m018.json']['audio_sha256'] = 'other'
        with self.assertRaises(ValueError):
            review(job,rows,files,stats)

    def test_foreign_lease(self):
        a = MagicMock()
        a.owned.return_value = MagicMock(), dict(phase='asr', token='foreign')
        with self.assertRaises(ValueError):
            m.ownership(a, 'ours')


if __name__ == '__main__':
    unittest.main()
