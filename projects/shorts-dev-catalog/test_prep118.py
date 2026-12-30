"""No scene, media, launch or filesystem writes. Tests use the pinned text receipts."""
from copy import deepcopy
import json
import unittest

import prep118 as p


class TestPreparation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lesson, cls.base, cls.raw = p.sources()
        cls.result = p.plan()
        cls.report = json.loads(cls.raw[p.Path(cls.base['pilot118_v2']['report'])])
        cls.score = list(p.desk.pilot())
        cls.trace = [json.loads(line) for line in
                     cls.raw[p.WORK/'trace.jsonl'].decode('utf-8-sig').splitlines()]
        review = json.loads(cls.raw[p.P/'trials/sibling-117-119-story-review-v1.json'])
        cls.story = next(x for x in review['rows'] if x['n']==118)

    def test_text_and_scope(self):
        r = self.result
        self.assertEqual((len(r['cues']),len(r['bindings']),r['textInputs']), (67,61,33))
        self.assertFalse(r['approved'] or r['scriptLocked'])
        self.assertTrue(r['holds'])
        self.assertEqual(self.story['crosswalk'][3]['assessment'], '누락')
        self.assertEqual(self.story['crosswalk'][5]['assessment'], '누락')
        self.assertEqual([r['cues'][i-1]['shot'] for i in (44,48,57)], ['D11','D12','D14'])

    def test_whole_word_no_fragment_or_game_clock(self):
        for cue,field,bad in ((1,'tick',1),(55,'spokenKo','끊겨'),(55,'tick',True),
                              (64,'en','x'*37),(60,'shot','D12')):
            with self.subTest(cue=cue,field=field):
                lesson = deepcopy(self.lesson)
                lesson['lines'][cue-1][field] = bad
                with self.assertRaises(ValueError):
                    p.check_lines(lesson,self.base,self.story)

    def test_every_tick_binds_same_cue(self):
        r = self.result
        self.assertEqual((r['distinct'],r['pilotStates'],r['missing']), (898,200,698))
        self.assertEqual(sum(r['missingByCue'].values()), len(r['toFilm']))
        for i,slots in r['bindings'].items():
            self.assertEqual(len(slots),61)
            for tick,(kind,n) in enumerate(slots):
                actual = self.score[n] if kind=='pilot' else p.desk.pose(*r['toFilm'][n])
                self.assertEqual(p.state(actual), p.state(p.desk.pose(i,tick)))

    def test_motion_without_new_ink(self):
        slots = self.result['bindings']
        for cue in (25,50):
            self.assertEqual(len(set(slots[cue])),61)
        self.assertEqual(len(set(slots[60])),1)
        self.assertEqual(slots[65][43],slots[65][44])
        self.assertNotEqual(slots[65][44],slots[65][45])  # point 18 arrives
        self.assertNotEqual(slots[65][45],slots[65][46])
        self.assertNotEqual(slots[55][59],slots[55][60])

    def test_conflicting_duplicate_rejected(self):
        report = deepcopy(self.report)
        a,b = [i for i,s in enumerate(self.score) if s['id']==26 and s['tick']<30]
        self.assertEqual(report['frames'][f'{a:05}.png'],report['frames'][f'{b:05}.png'])
        report['frames'][f'{b:05}.png'] = '0'*64
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            p.pilot_index(report,self.score,self.trace)

    def test_false_raster_readback_rejected(self):
        trace = deepcopy(self.trace)
        trace[12]['readback'][0] = '0'*64
        with self.assertRaisesRegex(ValueError,'Trace 12'):
            p.pilot_index(self.report,self.score,trace)

    def test_cold_and_warm_are_not_free(self):
        m = self.result['measurements']
        self.assertEqual((m['whiteCells'],m['changedCells']),(16317,58))
        self.assertEqual((m['fullReplay'],m['coldPayload'],m['warmPayload']),(120,65584,48))
        base = deepcopy(self.base)
        base['measurements']['resume']['tailBytes'] = 0
        with self.assertRaisesRegex(ValueError,'Resume'):
            p.measurements(base)

    def test_crop_excludes_twenty_point_target(self):
        g = self.result['measurements']['geometry']
        self.assertEqual(g['previousCentresVisible'],[False,False,True])
        self.assertGreater(g['proposedCellPx375'],4)
        self.assertEqual([s['nearestNumber'] for s in g['samples']], [2,4,9])
        self.assertTrue(all(s['cornerWhite'] for s in g['samples']))

    def test_foreign_clock_is_not_source_evidence(self):
        g = self.result['game']
        self.assertEqual(g['alternateEqualCropRuns10plus']['G2a'],[[4529,4548]])
        self.assertTrue(all(s['sourcePts'] is None for s in g['windows'].values()))
        base = deepcopy(self.base)
        base['gameCandidates']['G2']['clip'] = p.ALT
        with self.assertRaisesRegex(ValueError,'Sibling window'):
            p.game_sources(base,self.raw)

    def test_forged_repeats_rejected(self):
        shot = dict(pixels=['x']*10+['y']*9, firstFrame=2, endExclusive=21,
                    adjacentEqualCrops=[i for i in range(1,19) if i!=10])
        self.assertEqual(p.crop_holds(shot),[[2,12]])
        shot['adjacentEqualCrops'].append(10)
        with self.assertRaisesRegex(ValueError,'Crop repeats'):
            p.crop_holds(shot)


if __name__ == '__main__':
    unittest.main()
