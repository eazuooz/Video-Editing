"""Synthetic takes against the reviewed flight metadata, without reading audio or video."""
import copy
import unittest
from unittest.mock import patch

import cue103 as cue
from series import read


def fixture():
    plan = read(cue.lock.DRAFT)
    limits = read(cue.lock.LOG)
    plan.update(status='locked', gameShots={})
    for k, s in limits['shots'].items():
        part = dict(window=k, pts=s['pts'].copy(), viewport=s['viewport'].copy(),
                    probes=copy.deepcopy(s['probes']))
        plan['gameShots'][k] = dict(clip=plan['clip'], sha256=limits['source'], confirmed=True,
                                    localScopeChecked=True, sourceAudio=False, cuts=[part],
                                    frames=len(s['pts'])*2, start=s['start'], end=s['end'])
    items, checks, transcripts = [], [], []
    for line in plan['lines']:
        i = line['id']
        samples = 33601 if i == 54 else 48019
        key = f'take-{i}'
        items.append(dict(id=i, shot=line['shot'], samples=samples, sha256=key, file=f'{i}.wav'))
        checks.append(dict(id=i, expected=line['ko'], sha256=key, seconds=samples/24000,
                           firstActiveMs=60, lastActiveMs=(samples//480-3)*20))
        words = [dict(text='첫', timestamp=[.1, .28]), dict(text='끝', timestamp=[.94, 1.15])]
        transcripts.append(dict(scene=f'c{i:03}', audio_sha256=key, words=words))
    return plan, dict(items=items), dict(items=checks), transcripts, limits


class SkyTiming(unittest.TestCase):
    def setUp(self):
        self.inputs = fixture()
        self.plan, self.voice, self.audit, self.words, self.limits = self.inputs

    def test_conserve_pcm_and_all_flight_frames(self):
        timing, rows = cue.build(*self.inputs)
        self.assertEqual(len(rows), timing['nativeImages'])
        self.assertEqual((timing['gameFrames'], timing['uniqueGameFrames']), (630, 315))
        cursor = 0
        for c in timing['cues']:
            self.assertEqual(c['start'], cursor)
            cursor += c['count']
            self.assertEqual(c['samples']+c['silence'], c['count']*400)
            self.assertGreaterEqual(c['silence'], 400*c['lead'])
            self.assertEqual(c['edges']['start'], c['lead']+6)
        self.assertEqual(timing['frames'], cursor)
        self.assertEqual(timing['engineFrames'], cursor-630)
        for key, frames in [('G1',210), ('G2',180), ('G3',240)]:
            seq = []
            for c in timing['cues']:
                if c['shot'] != key:
                    continue
                self.assertEqual(c['scale'], '1/90000')
                self.assertEqual(c['sourceOffset'], len(seq))
                self.assertEqual(c['count'] % 2, 0)
                seq.extend(c['sourcePts'])
            self.assertEqual(seq, [t for t in self.limits['shots'][key]['pts'] for _ in range(2)])
            self.assertEqual(len(seq), frames)
        left, right = timing['cues'][-2:]
        self.assertEqual(right['sourcePts'][0]-left['sourcePts'][-1], 3000)
        self.assertGreaterEqual(timing['finalClearFrames'], 24)

    def test_seekable_ticks_and_reveals(self):
        timing, rows = cue.build(*self.inputs)
        seen = set()
        for c in timing['cues'][2:53]:
            i = c['id']
            self.assertEqual(c['clockFrames'], sorted(c['clockFrames']))
            self.assertEqual(set(c['clockFrames']), {30} if i in cue.HOLDS else set(range(61)))
            for f, (s, j, index) in enumerate(c['views']):
                self.assertEqual((s,j), (c['shot'],f))
                self.assertEqual(rows[index], cue.pose(i,j,c['count'],c['edges']))
                seen.add(index)
        self.assertEqual(seen, set(range(len(rows))))
        self.assertEqual({r['count'] for r in rows if r['view']==4}, set(range(33)))
        heights = [r['height'] for r in rows if r['view'] in (6,7)]
        self.assertEqual(heights, sorted(heights))
        self.assertEqual((heights[0], heights[-1]), (2,75))
        self.assertEqual([r['height'] for r in rows if r['id']==43], [24])
        for i in (4,8,11,19,27,30,32,34,37,41,42,44,48,49,51,52):
            self.assertNotIn(i, cue.HOLDS)

    def test_change_last_split_for_longer_first_take(self):
        first = cue.build(*self.inputs)[0]['cues'][-2:]
        self.voice['items'][53]['samples'] += 4000
        self.audit['items'][53].update(seconds=self.voice['items'][53]['samples']/24000,
                                       lastActiveMs=1500)
        second = cue.build(*self.inputs)[0]['cues'][-2:]
        self.assertGreater(second[0]['count'], first[0]['count'])
        self.assertEqual(second[0]['sourcePts']+second[1]['sourcePts'],
                         first[0]['sourcePts']+first[1]['sourcePts'])

    def test_failure_on_oversized_or_misidentified_audio(self):
        for row, field, val in [(self.voice['items'][1], 'shot', 'G1'),
                                (self.audit['items'][1], 'expected', 'changed'),
                                (self.words[3], 'scene', 'c007'),
                                (self.words[4], 'audio_sha256', 'old'),
                                (self.words[5]['words'][1], 'timestamp', [.2,.4]),
                                (self.words[6]['words'][1], 'timestamp', [.9,None]),
                                (self.words[7], 'words', []),
                                (self.audit['items'][8], 'lastActiveMs', 2300)]:
            with self.subTest(field=field), patch.dict(row,{field:val}), self.assertRaises(ValueError):
                cue.build(*self.inputs)
        for idx in (0,1,53,54):
            with patch.dict(self.voice['items'][idx],samples=96000), \
                    patch.dict(self.audit['items'][idx],seconds=4), self.assertRaisesRegex(ValueError,'fit'):
                cue.build(*self.inputs)

    def test_minimum_tail_and_pair_boundary(self):
        check = self.audit['items']
        self.assertEqual(cue.game_timing('G1', {}, {1:205}, check), {1:(0,210)})
        self.assertEqual(cue.game_timing('G2', {}, {2:175}, check), {2:(0,180)})
        with self.assertRaises(ValueError):
            cue.game_timing('G2', {'lead':1}, {2:175}, check)
        for n in range(85, 106):
            slots = cue.game_timing('G3', {}, {54:n, 55:120}, check)
            self.assertEqual(slots[54][1] % 2, 0)
            self.assertEqual(slots[54][1]+slots[55][1], 240)
            self.assertGreaterEqual(slots[55][1], 125)

    def test_timing_and_panel_tampering(self):
        game = self.plan['gameShots']['G2']
        cut = game['cuts'][0]
        for obj, k, value in [(self.limits,'scale',1000), (self.limits,'step',3001),
                              (cut,'pts',cut['pts'][1:]), (cut,'viewport',[0,0,720,720]),
                              (cut,'probes',[[1180,230],[1180,660]]), (cut,'window','G3'),
                              (game,'end',208), (game,'sourceAudio',True),
                              (game,'localScopeChecked',False), (game,'confirmed',False)]:
            with self.subTest(key=k), patch.dict(obj,{k:value}), self.assertRaises(ValueError):
                cue.timeline_clips('G2', game, self.limits)

    def test_short_line_keeps_every_animation_tick(self):
        self.voice['items'][3]['samples'] = 18000
        self.audit['items'][3].update(lastActiveMs=720, seconds=.75)
        self.words[3]['words'][1]['timestamp'] = [.4,.64]
        c = cue.build(*self.inputs)[0]['cues'][3]
        self.assertEqual(c['clockFrames'].index(60), 66)
        self.assertEqual(c['count'], 74)

    def test_running_time_limit(self):
        self.voice['items'][5]['samples'] = 24000*180
        self.audit['items'][5].update(seconds=180)
        with self.assertRaisesRegex(ValueError,'running time'):
            cue.build(*self.inputs)


if __name__ == '__main__':
    unittest.main()
