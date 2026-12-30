"""CPU-only checks of 116 script, pilot identity and game source windows."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import bind116 as b


class Bind116(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft = b.capture.lesson()
        cls.docs = b._documents()
        cls.plan = cls.docs[b.PLAN]
        cls.bridge = cls.docs[b.PILOT]

    def test_new_script_existing_capture_interface(self):
        b.capture.compatible(self.draft, self.plan)
        self.assertEqual(self.draft['status'], 'draft')
        self.assertEqual(self.plan['status'], 'locked')
        self.assertEqual(self.plan['lines'][11]['ko'], '이번엔 다 같이 움직여요.')
        scenes = b.paragraphs(self.plan)
        self.assertEqual([s['id'] for s in scenes], [f's{i:02d}' for i in range(1, 17)])
        self.assertEqual([x for s in scenes for x in s['cues']], self.draft['lines'])
        self.assertEqual(len(self.plan['anchors']), 51)
        self.assertEqual(self.plan['anchors'][21]['phrase'], '반 초')
        self.assertTrue(self.plan['approvedForNarration'] and self.plan['localReviewOnly'])
        self.assertFalse(any(self.plan[k] for k in ('voiceTimed', 'humanApproved', 'publicUseConfirmed',
                                                   'finalCapture', 'videoComplete', 'uploaded')))
        self.assertEqual(list(self.docs), [*b.LINK.values(), b.PILOT, b.TRIAL, b.PLAN])

    def test_separate_keys_and_guides(self):
        self.assertEqual(self.bridge['measuredKeys'], {'v1': 15, 'v2': 37})
        self.assertEqual(self.bridge['planSha'], b.signature(self.plan))
        self.assertEqual(self.docs[b.TRIAL]['pilotSha'], b.signature(self.bridge))
        for shot, test in self.bridge['experiments'].items():
            version = 'v2' if shot in ('D1', 'D3', 'D5', 'D9', 'D11', 'D12') else 'v1'
            record = self.docs[b.LINK[version]]
            self.assertEqual(test['capture']['sha256'], b.signature(record))
            self.assertEqual(test['diagnostics'], record['diagnostics'])
            self.assertEqual(record['inputs']['plan'], b.signature(self.plan))
            self.assertEqual(record['diagnostics']['sha256'], b.sha(b.RAW[version]))
            self.assertEqual(record['guide'], 'guide116_v2.py')
        self.assertEqual(self.bridge['experiments']['D13']['keys'], [[0, 202], [60, 209], [120, 219]])

    def test_cuts_and_anchors(self):
        games = self.plan['gameShots']
        self.assertEqual([r['frames'] for r in games.values()], [237, 163, 205])
        self.assertEqual([r['anchors'][0]['spokenKo'] for r in games.values()], ['물결이', '먼 풀까지', '차례로'])
        for key, (first, end) in b.WINDOWS.items():
            slot = games[key]
            cut, = slot['cuts']
            self.assertEqual(cut['pts'], list(range(256*first, 256*end, 256)))
            self.assertEqual(cut['stop']-cut['first'], slot['frames'])
            self.assertTrue(slot['localScopeChecked'])
            self.assertFalse(slot['sourceAudio'] or slot['publicApproval'])

    def test_refuse_flash_or_shifted_presentation_time(self):
        for field, change in [('sourceFrames60', [199254, 199460]), ('span', [1, 206]),
                              ('pts', [51009025, 51061504]), ('anchorSourceFrame', 199460)]:
            draft = deepcopy(self.draft)
            draft['gameCandidates']['G3'][field] = change
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'G3 source timing'):
                b.games(draft)

    def test_attribution_and_bilingual_checks(self):
        draft = deepcopy(self.draft)
        draft['sources'][0]['cues'] = [44, 45]
        with self.assertRaisesRegex(ValueError, 'developer attribution'):
            b.sources(draft)
        draft['lines'][20]['en'] = ''
        with self.assertRaisesRegex(ValueError, 'translation'):
            b.paragraphs(draft)

    def test_read_only_voice_request(self):
        hashes = {p: b.signature(doc) for p, doc in self.docs.items()}
        sha = b.sha
        with patch.object(b, 'sha', lambda p: hashes[p] if p in hashes else sha(p)):
            request = b.inspect_locked()
            self.assertEqual(request['planSha'], hashes[b.PLAN])
            self.assertEqual(len(request['scenes']), 16)
            self.assertEqual(request['channel']['id'], 'voxcpm2-yamyam-v1')
            hashes[b.LINK['v2']] = '0'*64
            with self.assertRaisesRegex(ValueError, 'field116-lesson-v3'):
                b.inspect_locked()

    def test_preserve_audio_and_partial_outputs(self):
        for occupied in (b.HOME, b.LINK['v1'], b.PILOT, b.TRIAL, b.PLAN):
            with self.subTest(occupied=occupied), patch.object(Path, 'exists', lambda p: p == occupied):
                with self.assertRaisesRegex(ValueError, 'Inspect'):
                    b.free()


if __name__ == '__main__':
    unittest.main()
