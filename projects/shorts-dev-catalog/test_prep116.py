"""Dry CPU tests against the local #116 lesson, source files and pilot JSONs."""
import unittest

import field116_v2 as model
import guide116_v2 as guide
import prep116 as prep


class Prep116Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = prep.plan()
        cls.bindings = cls.report['bindings']
        cls.cues = {r['id']: r for r in cls.report['cues']}

    def test_coverage_and_budget(self):
        r = self.report
        self.assertEqual(set(self.cues), set(range(1, 52)))
        self.assertEqual((r['modelTicks'], len(r['poses']), r['measuredKeys']), (1515, 1216, 52))
        self.assertEqual((len(r['toFilm']), len(r['extraCandidates'])), (1171, 25))
        self.assertFalse(r['speechTimed'] or r['pngsRead'] or r['finalCapture'])
        keys = {self.bindings[s][t] for s, t in r['toFilm']}
        self.assertEqual(len(keys), len(r['toFilm']))
        self.assertEqual(keys, {k for k, p in r['poses'].items() if not p['selected']})
        for s, last in model.LAST_TICK.items():
            ticks = [t for z in r['cues'] if z['shot'] == s and z['modelRun']
                     for t in range(*z['modelRun'])]
            self.assertEqual(ticks, list(range(last+1)))
            self.assertEqual(len(self.bindings[s]), len(ticks))
            for t in ticks:
                self.assertEqual(prep.pose_key(model.packet(s, t)), self.bindings[s][t])

    def test_no_false_game_extensions(self):
        for i, (start, stop) in ((1, (200412, 200649)), (25, (206249, 206412)),
                                 (51, (199254, 199459))):
            cue = self.cues[i]
            self.assertEqual(cue['sourceSpan'], [start, stop])
            self.assertEqual(cue['maxFrames'], stop-start)
            self.assertNotIn('modelRun', cue)
        d, _ = prep.evidence()
        d['gameCandidates']['G2']['cueImpact'][0]['windowF60'][0] = 206248
        with self.assertRaisesRegex(ValueError, 'studied span'):
            prep.anchors(d)

    def test_phrase_requires_whole_words(self):
        d, _ = prep.evidence()
        d['lines'][0]['ko'] = '풀밭에 왜 물결이란 게 생길까요?'
        with self.assertRaisesRegex(ValueError, 'Cue 1 '):
            prep.anchors(d)

    def test_pair_crests_and_turn(self):
        self.assertEqual([self.cues[i]['focusTick'] for i in (19, 20, 21, 22)], [0, 60, 0, 30])
        self.assertEqual(self.cues[49]['modelRun'], [60, 61])
        self.assertEqual(self.cues[50]['modelRun'][0], 61)
        turn = self.bindings['D13']
        self.assertEqual(turn.count(turn[60]), 1)
        self.assertEqual(turn[:61], turn[60:][::-1])
        self.assertEqual(turn[:61], self.bindings['D4'])
        self.assertNotEqual(guide.captions(model.packet('D13', 59)),
                            guide.captions(model.packet('D13', 61)))
        fast = self.bindings['D5']
        self.assertEqual(len(set(fast[29:32])), 3)
        self.assertNotEqual(turn[60], fast[30])
        self.assertNotEqual(self.report['poses'][turn[60]]['selected'][0]['pngSha'],
                            self.report['poses'][fast[30]]['selected'][0]['pngSha'])

    def test_switches(self):
        for s, left, right in (('D3', 120, 121), ('D3', 241, 242), ('D8', 29, 30),
                               ('D9', 29, 30), ('D10', 24, 25), ('D10', 51, 52),
                               ('D12', 30, 31), ('D12', 89, 90)):
            self.assertNotEqual(self.bindings[s][left], self.bindings[s][right])
        self.assertEqual(self.cues[9]['focusTick'], 120)
        self.assertGreater(model.packet('D2', 119)['probeOffsets'][0], 0)
        self.assertEqual(model.packet('D2', 120)['probeOffsets'][::2], [0, .1, .4])
        self.assertEqual(self.bindings['D12'][90], self.bindings['D12'][120])
        self.assertNotEqual(self.bindings['D6'][90], self.bindings['D7'][90])

    def test_misplaced_and_unmeasured_candidates(self):
        row = model.packet('D12', 60)
        row['flagXYZ'][-3] += 50
        with self.assertRaisesRegex(ValueError, 'cropped'):
            prep.geometry(row)
        _, reports = prep.evidence()
        with self.assertRaisesRegex(ValueError, 'Legacy pose mismatch'):
            prep.sample(model.packet('D4', 58), guide.resolve('D4', 60), reports['v1'])
        with self.assertRaisesRegex(ValueError, 'V2 shot mismatch'):
            prep.sample(model.packet('D5', 31), guide.resolve('D5', 30), reports['v2'])


if __name__ == '__main__':
    unittest.main()
