"""Lightweight timing tests. Use synthetic speech and clocks only."""
import copy
import unittest
from unittest.mock import patch

import cue100 as cue
import score100
from series import P, read


class MailVanCues(unittest.TestCase):
    def setUp(self):
        clock = tuple(round(i*1000/30) for i in range(cue.cadence.TOTAL))
        fake = patch.object(cue.cadence, 'observed', return_value=clock)
        fake.start()
        self.addCleanup(fake.stop)
        self.plan = read(P/'drafts/100-pilot.json')
        self.plan['gameShots'] = {}
        self.limits = dict(shots={}, scale=1000, source='video')
        for j, name in enumerate(cue.GAMES):
            first, end = j*120, j*120+102
            pts = list(clock[first:end])
            region = [420, 0, 1080, 1080]
            self.limits['shots'][name] = dict(pts=pts, viewport=region,
                                              firstFrame=first, endExclusive=end)
            self.plan['gameShots'][name] = dict(
                clip=self.plan['clip'], sha256='video', frames=204,
                start=pts[0]/1000, end=clock[end]/1000,
                cuts=[dict(window=name, pts=pts.copy(), viewport=region.copy())])
        items, audit, self.raw = [], [], []
        for line in self.plan['lines']:
            i = line['id']
            samples = 48019
            key = f'take-{i}'
            items.append(dict(id=i, shot=line['shot'], samples=samples,
                              sha256=key, file=f'{i}.wav'))
            audit.append(dict(id=i, expected=line['ko'], sha256=key, seconds=samples/24000,
                              firstActiveMs=60, lastActiveMs=1940))
            marks = [(0.1, '첫'), (1.4, '마지막')]
            if i == 21:
                marks = [(.1, '올라갈'), (.45, '아래로,'), (.9, '내려갈'), (1.3, '위로.')]
            if i == 27:
                marks = [(.1, '가운데가'), (.75, '넘어가야'), (1.4, '올라갑니다.')]
            words = [dict(text=s, timestamp=[a, a+.25]) for a, s in marks]
            self.raw.append(dict(scene=f'c{i:03}', audio_sha256=key, words=words))
        self.voice = dict(items=items)
        self.audit = dict(items=audit)

    def build(self):
        return cue.build(self.plan, self.voice, self.audit, self.raw, self.limits)

    def test_whole_timeline_and_seekable_views(self):
        timing, rows = self.build()
        self.assertEqual(timing['gameFrames'], 8*204)
        self.assertEqual(timing['uniqueGameFrames'], 8*102)
        self.assertEqual(len(rows), timing['nativeImages'])
        self.assertEqual(len(rows), 61*(len(score100.VIEWS)-len(cue.HOLDS))+len(cue.HOLDS))
        used = set()
        frame = 0
        for c in timing['cues']:
            i = c['id']
            self.assertEqual(c['start'], frame)
            frame += c['count']
            self.assertEqual(c['samples']+c['silence'], c['count']*400)
            self.assertGreaterEqual(c['silence'], 400*c['lead'])
            if 'sourcePts' in c:
                pts = self.limits['shots'][c['shot']]['pts']
                self.assertEqual(c['sourcePts'], [t for p in pts for t in (p,p)])
                self.assertEqual(c['count'], 204)
                self.assertEqual(c['scale'], '1/1000')
                self.assertEqual(c['edges']['start'], c['lead']+6)
                continue
            self.assertEqual(len(c['views']), c['count'])
            self.assertEqual(len(c['clockFrames']), c['count'])
            for local, (label, index, pic) in enumerate(c['views']):
                self.assertEqual((label, index), (c['shot'], local))
                self.assertEqual(rows[pic]['tick'], c['clockFrames'][local])
                self.assertEqual(rows[pic]['view'], int(label[1:]))
                used.add(pic)
            for t in (0, c['count']//2, c['count']-1):
                self.assertEqual(cue.pose(i, t, c['count'], c['edges']), rows[c['views'][t][2]])
        self.assertEqual(used, set(range(len(rows))))
        self.assertEqual(frame, timing['frames'])
        self.assertEqual(frame-timing['gameFrames'], timing['engineFrames'])

    def test_holds_keep_the_model_still_but_do_not_freeze_reveals(self):
        timing, _ = self.build()
        for c in timing['cues']:
            i = c['id']
            if i not in score100.VIEWS:
                continue
            if i in cue.HOLDS:
                self.assertEqual(set(c['clockFrames']), {30})
                self.assertEqual(len(set(v[2] for v in c['views'])), 1)
                a, b = score100.pose(i, 0), score100.pose(i, 60)
                a.pop('tick')
                b.pop('tick')
                self.assertEqual(a, b)
            else:
                self.assertEqual(set(c['clockFrames']), set(range(61)))
                self.assertEqual(c['clockFrames'], sorted(c['clockFrames']))
        for i in (6, 7, 25, 36, 39, 53, 54, 57, 59, 64, 65):
            self.assertNotIn(i, cue.HOLDS)

    def test_damper_and_curb_events_hit_their_words(self):
        timing, _ = self.build()
        checks = timing['cues']
        damper = checks[20]['clockFrames']
        self.assertEqual((damper[27], damper[78]), (5, 15))
        self.assertLess(score100.pose(21, damper[27])['damper'][1], 0)
        self.assertGreater(score100.pose(21, damper[78])['damper'][1], 0)
        curb = checks[26]['clockFrames']
        self.assertEqual(score100.pose(27, curb[44])['ray'], 0)
        self.assertEqual(score100.pose(27, curb[45])['ray'], .08)
        for i in cue.PAIRS:
            frames = checks[i-1]['clockFrames']
            self.assertEqual(frames.index(60)-frames.index(1), 59)

    def test_invalid_audio_or_word_evidence_cannot_pass(self):
        for where, field, value in [
                (self.raw[1], 'audio_sha256', 'other'),
                (self.raw[1]['words'][0], 'timestamp', [.1, .1]),
                (self.raw[1]['words'][1], 'timestamp', [.2, .7]),
                (self.raw[1]['words'][1], 'timestamp', [1.4, None]),
                (self.raw[20]['words'][1], 'text', '의미불명'),
                (self.audit['items'][0], 'expected', 'stale'),
                (self.voice['items'][0], 'samples', 80000)]:
            with self.subTest(field=field, value=value), patch.dict(where, {field:value}):
                with self.assertRaises(ValueError):
                    self.build()
        self.voice['items'][0]['samples'] = 80000
        self.audit['items'][0]['seconds'] = 80000/24000
        with self.assertRaisesRegex(ValueError, 'do not fit'):
            self.build()

    def test_longest_insert_leaves_five_tail_frames_without_negative_lead(self):
        self.voice['items'][8]['samples'] = 199*400
        self.audit['items'][8]['seconds'] = 199/60
        timing, _ = self.build()
        c = timing['cues'][8]
        self.assertEqual((c['lead'], c['count'], c['silence']), (0, 204, 2000))
        self.plan['gameShots']['G2']['lead'] = 1
        with self.assertRaisesRegex(ValueError, 'do not fit'):
            self.build()

    def test_missing_pts_wrong_scale_and_wrong_cut(self):
        take = self.plan['gameShots']['G1']
        for name in ('pts', 'scale', 'end', 'viewport', 'window'):
            bad = copy.deepcopy(take)
            source = copy.deepcopy(self.limits)
            if name == 'pts':
                bad['cuts'][0]['pts'].pop(1)
            if name == 'scale':
                source['scale'] = 90000
            if name == 'end':
                bad['end'] -= .033
            if name == 'viewport':
                bad['cuts'][0]['viewport'][0] += 1
            if name == 'window':
                bad['cuts'][0]['window'] = 'G2'
            with self.subTest(name=name), self.assertRaises(ValueError):
                cue.timeline_clips('G1', bad, source)

    def test_short_motion_adds_only_a_tail_and_preserves_the_next_line(self):
        item = self.voice['items'][1]
        item['samples'] = 18401
        self.audit['items'][1].update(seconds=item['samples']/24000, lastActiveMs=720)
        self.raw[1]['words'][1]['timestamp'] = [.4, .7]
        timing, _ = self.build()
        c = timing['cues'][1]
        self.assertEqual(c['clockFrames'].index(60), 66)
        self.assertEqual(c['count'], 74)
        self.assertEqual(timing['cues'][2]['start'], 204+74)
        self.assertEqual(cue.pause({'lastActiveMs': 1000}, {'firstActiveMs':0}, 60, False), 8)
        self.assertEqual(cue.pause({'lastActiveMs': 1000}, {'firstActiveMs':0}, 60, True), 14)
        self.assertEqual(cue.pause({'lastActiveMs': 1000}, None, 60, True), 12)


if __name__ == '__main__':
    unittest.main()
