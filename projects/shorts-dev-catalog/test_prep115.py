"""Small read-only v2 draft checks. No media decoding or synthesis."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import prep115 as prep


class Revision115(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft, cls.docs, cls.pins = prep.inputs()

    def test_catalog_draft_only(self):
        with patch.object(Path, 'write_bytes', side_effect=AssertionError('write')), \
                patch.object(Path, 'write_text', side_effect=AssertionError('write')):
            candidate = prep.build()
        json.dumps(candidate, allow_nan=False)
        self.assertTrue(candidate['metadataChecked'] and candidate['localReviewOnly'])
        self.assertFalse(candidate['approvedForNarration'] or candidate['scriptLocked'] or candidate['mediaRehashed'])
        self.assertEqual(len(candidate['protectedSibling']), 3)
        self.assertEqual(candidate['channel']['id'], 'voxcpm2-yamyam-v1')
        self.assertEqual(candidate['draft'], self.draft)
        self.assertEqual([s['id'] for s in candidate['scenes']], [f's{i:02}' for i in range(1, 16)])
        self.assertEqual([r for s in candidate['scenes'] for r in s['cues']], self.draft['lines'])
        self.assertEqual(candidate['pilots']['D12']['modelIds'], [12, 13, 14, 15])
        self.assertEqual(candidate['pilots']['D4']['modelIds'], [12, 13, 14, 15])
        self.assertNotEqual(candidate['pilots']['D12']['checkSha'], candidate['pilots']['D4']['checkSha'])
        games = candidate['gameSlots']
        self.assertEqual([s['frames'] for s in games.values()], [214, 247, 275])
        self.assertEqual([a['spokenKo'] for a in games['G3']['anchors']], ['표시해요', '훑진'])
        self.assertFalse(any(s['confirmed'] or s['sourceAudio'] for s in games.values()))

    def test_never_resume_through_old_outputs(self):
        with patch.object(Path, 'exists', lambda p: p == prep.D/'audio/115'):
            with self.assertRaisesRegex(ValueError, 'audio/115'):
                prep.vacant()

    def test_bilingual_or_anchor_drift(self):
        for change in ({'en': ''}, {'ko': '틀린 단어입니다.'}, {'id': 1}, {'shot': 'D11'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                draft = deepcopy(self.draft)
                draft['lines'][45].update(change)
                prep.paragraphs(draft)

    def test_wrong_cut_credit_or_claim(self):
        for change in ({'sourceAudio': True}, {'sourceF60': [51966, 52242]}, {'confirmed': True},
                       {'publicUseConfirmed': True}, {'credit': {}}, {'viewport': [0, 0, 1080, 1080]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                draft = deepcopy(self.draft)
                draft['gameCandidates']['G3'].update(change)
                prep.games(draft, self.docs, self.pins)

    def test_anchor_must_stay_within_reviewed_window(self):
        draft = deepcopy(self.draft)
        draft['cueActions']['26']['anchorSourceF60'] = [13350, 13484]
        with self.assertRaisesRegex(ValueError, 'G2 anchor'):
            prep.games(draft, self.docs, self.pins)

    def test_drop_timing_and_old_cue_collision(self):
        for scenario in ('early', 'old', 'engine'):
            draft = deepcopy(self.draft)
            if scenario == 'early':
                draft['experiments'][3]['sync']['14'][-1]['samples'][0] -= 1
            elif scenario == 'old':
                draft['cueActions']['16']['sourceCueId'] = 16
            else:
                draft['experiments'][1]['why'] = 'Unity'
            with self.subTest(scenario=scenario), self.assertRaises(ValueError):
                prep.pilots(draft, self.docs, self.pins)


if __name__ == '__main__':
    unittest.main()
