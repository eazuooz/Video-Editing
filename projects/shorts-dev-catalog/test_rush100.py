"""No codecs, rendering or recording. Synthetic speech, measured source timestamps."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import rush100 as rush
from series import read


class MailVanPanels(unittest.TestCase):
    def setUp(self):
        self.plan = read(rush.PLAN)
        self.limits = read(rush.CONTACT)
        cues, start = [], 0
        for line in self.plan['lines']:
            shot = line['shot']
            c = dict(id=line['id'], shot=shot, start=start, count=60+line['id'])
            if shot.startswith('G'):
                # Independent expected pairs, not the time sampler under test.
                pts = self.limits['shots'][shot]['pts']
                c.update(count=204, scale='1/1000', sourcePts=[p for p in pts for _ in range(2)])
            start += c['count']
            cues.append(c)
        self.job = dict(frames=start, engineFrames=start-1632, gameFrames=1632,
                        uniqueGameFrames=816, cues=cues, shortages=[])

    def test_eight_measured_windows(self):
        rows = rush.layout(self.plan, self.job, self.limits)
        self.assertEqual(len(rows), 1632)
        self.assertEqual(len(set(r['file'] for r in rows)), 1632)
        self.assertEqual(len(set(r['sourcePts'] for r in rows)), 816)
        self.assertEqual([r['id'] for r in rows[::204]], [1, 9, 23, 35, 44, 51, 56, 60])
        for cue in self.job['cues']:
            window = [r for r in rows if r['id'] == cue['id']]
            if not cue['shot'].startswith('G'):
                self.assertFalse(window)
                continue
            self.assertEqual([r['frame'] for r in window], list(range(cue['start'], cue['start']+204)))
            self.assertEqual([r['sourcePts'] for r in window], cue['sourcePts'])
            self.assertEqual([r['sourceIndex'] for r in window[::2]], list(range(102)))
            for a, b in zip(window[::2], window[1::2], strict=True):
                for key in ('detailBox', 'sourceIndex', 'sourcePts'):
                    self.assertEqual(a[key], b[key])
                left, top, right, bottom = a['detailBox']
                self.assertTrue(0 <= left < right <= 1920 and 0 <= top < bottom <= 1080)
                self.assertEqual((right-left)*440, (bottom-top)*820)
                self.assertEqual(a['file'], f"{a['frame']:06d}.jpg")

    def test_framing_anchors(self):
        rows = rush.layout(self.plan, self.job, self.limits)
        for n, t, centre in (('G1', 0, (940, 658)), ('G1', 20, (1029, 645)),
                             ('G7', 23, (609, 634)), ('G8', 101, (1121, 502))):
            a, b = [r for r in rows if r['shot'] == n and r['sourceIndex'] == t]
            x, y, r, s = a['detailBox']
            self.assertEqual(((x+r)/2, (y+s)/2), centre)
            self.assertEqual(b['frame'], a['frame']+1)
        with patch.object(rush.focus, 'box_for', return_value=(0, 0, 410, 221)):
            with self.assertRaises(ValueError):
                rush.layout(self.plan, self.job, self.limits)

    def test_reject_time_drift_audio_or_a_changed_crop(self):
        for mutation in ('hold', 'scale', 'offset', 'skip', 'audio', 'crop', 'missing'):
            job, plan = deepcopy(self.job), deepcopy(self.plan)
            first = job['cues'][0]
            if mutation == 'hold':
                first['sourcePts'][4] = first['sourcePts'][3]
            if mutation == 'scale':
                first['scale'] = '1/90000'
            if mutation == 'offset':
                job['cues'][8]['start'] += 1
            if mutation == 'skip':
                first['count'] -= 1
            if mutation == 'audio':
                plan['gameShots']['G4']['sourceAudio'] = True
            if mutation == 'crop':
                plan['gameShots']['G5']['cuts'][0]['viewport'][0] += 1
            if mutation == 'missing':
                job['cues'].pop()
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                rush.layout(plan, job, self.limits)

    def test_voice_gate_has_to_match_all_inputs(self):
        gate = dict(n=100, plan='p', voice='v', timing='t', reviewed=list(range(1, 71)), holds=[])
        job = dict(plan='p', voice='v')
        rush.check_gate(gate, job, 't', 'p', 'v')
        for key, value in (('n', 99), ('plan', 'q'), ('voice', 'z'), ('timing', 'r'),
                           ('holds', [1]), ('reviewed', [1, 2])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                rush.check_gate(dict(gate, **{key: value}), job, 't', 'p', 'v')
        for key in ('plan', 'voice'):
            with self.assertRaises(ValueError):
                rush.check_gate(gate, dict(job, **{key: 'stale'}), 't', 'p', 'v')


if __name__ == '__main__':
    unittest.main()
