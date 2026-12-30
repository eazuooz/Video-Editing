"""Fixture checks for the bridge. No activation, model, rendering or writes."""
import unittest
from unittest.mock import patch

import bind115 as bridge
import prep115 as prep


class TestBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        draft, docs, pins = prep.inputs()
        cls.docs = bridge._documents(draft, prep.games(draft, docs, pins), prep.pilots(draft, docs, pins))
        cls.plan, cls.pilot = cls.docs[bridge.PLAN], cls.docs[bridge.PILOT]
        cls.draft = draft

    def test_narration_only(self):
        self.assertEqual(self.draft['status'], 'draft')
        self.assertEqual(self.plan['status'], 'locked')
        self.assertTrue(self.plan['approvedForNarration'] and self.plan['localReviewOnly'])
        self.assertFalse(any(self.plan[k] for k in ('voiceTimed', 'humanApproved', 'finalCapture',
                                                   'uploaded', 'videoComplete', 'publicUseConfirmed')))
        self.assertEqual(self.plan['lines'], self.draft['lines'])
        self.assertEqual(self.pilot['planSha'], bridge.signature(self.plan))
        self.assertEqual(self.docs[bridge.TRIAL]['pilotSha'], bridge.signature(self.pilot))
        self.assertEqual(list(self.docs), [bridge.SAND, bridge.DROP, bridge.PILOT, bridge.TRIAL, bridge.PLAN])
        self.assertTrue(all(p.parent in (prep.Q, prep.P/'trials', prep.P/'plans') for p in self.docs))

    def test_independent_pilot_namespaces(self):
        tests = self.pilot['experiments']
        self.assertEqual(len(tests), 12)
        for key, record in tests.items():
            target = bridge.DROP if key == 'D12' else bridge.SAND
            bound = self.docs[target]
            self.assertEqual(bound['inputs']['plan'], self.pilot['planSha'])
            self.assertEqual(set(bound['inputs']['assets']), set(self.plan['assetSelection']['inputs']))
            self.assertEqual(bridge.signature(bound), record['capture']['sha256'])
            self.assertEqual(bound['diagnostics'], record['diagnostics'])
            raw, stamp = prep.document(prep.Q/record['diagnostics']['path'])
            self.assertEqual(stamp, record['checkSha'])
            self.assertEqual(bound['capture'], raw['capture'])
            self.assertEqual(bound['frames'], raw['frames'])
        self.assertEqual(tests['D4']['modelIds'], tests['D12']['modelIds'])
        self.assertNotEqual(tests['D4']['capture'], tests['D12']['capture'])
        self.assertIn('118', tests['D9']['observation'])
        self.assertIn('12칸', tests['D11']['observation'])

    def test_three_independent_source_windows(self):
        for key, (clip, start, end) in prep.GAMES.items():
            game = self.plan['gameShots'][key]
            cut, = game['cuts']
            self.assertEqual(clip, game['clip'])
            self.assertEqual(cut['pts'], list(range(256*start, 256*end, 256)))
            self.assertEqual(cut['stop']-cut['first'], end-start)
            self.assertFalse(game['sourceAudio'] or game['publicApproval'])
            self.assertTrue(game['localScopeChecked'])

    def test_locked_verification_without_writing(self):
        hashes = {p: bridge.signature(obj) for p, obj in self.docs.items()}
        def virtual_sha(path):
            return hashes[path] if path in hashes else prep.sha(path)
        with patch.object(bridge, 'sha', virtual_sha):
            request = bridge.inspect_locked()
            self.assertEqual(request['planSha'], hashes[bridge.PLAN])
            self.assertEqual(len(request['scenes']), 15)
            hashes[bridge.DROP] = '0'*64
            with self.assertRaisesRegex(ValueError, 'drop115-lesson-v2'):
                bridge.inspect_locked()

    def test_protect_partial_output_and_directory_alias(self):
        with patch.object(bridge.Path, 'exists', lambda p: p == bridge.SAND):
            with self.assertRaisesRegex(ValueError, 'sand115-lesson-v2'):
                bridge.free()
        with patch.object(bridge.Path, 'resolve', lambda p: prep.catalog.ROOT if p == bridge.PILOT else p):
            with self.assertRaisesRegex(ValueError, 'redirect'):
                bridge.local(bridge.PILOT, prep.D)


if __name__ == '__main__':
    unittest.main()
