"""Read-only checks of the #118 proposal. No media or production workers."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import bind118 as b


class DeskBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(b.windows,'prepare',side_effect=AssertionError('Must also work after lock')), \
             patch.object(b,'exclusive',side_effect=AssertionError('No reservation')), \
             patch.object(b.field,'verify',side_effect=AssertionError('No contact sheet access')):
            cls.docs = b.build()
            cls.plan = cls.docs[b.PLAN]
            cls.review,cls.log,_,_ = b.observation()
        cls.pilot = b.read(b.RAW)
        cls.draft = b.read(b.P/'drafts/118-lesson-v2.json')

    def test_order_and_change(self):
        scenes = b.paragraphs(self.plan)
        self.assertEqual([s['shot'] for s in scenes if s['shot'].startswith('G')],['G1','G2','G3'])
        self.assertEqual([s['id'] for s in scenes],[f's{i:02}' for i in range(1,19)])
        lines = [r for s in scenes for r in s['cues']]
        self.assertEqual(lines,b.reviewed_lines(self.draft))
        self.assertEqual([l['id'] for l,d in zip(lines,self.draft['lines'],strict=True) if l!=d],[29,30])
        self.assertEqual('선을 따라가 볼까요? 연에서 점 하나를 놓치면요?',scenes[8]['text'])
        self.assertEqual('D8',scenes[9]['shot'])
        self.assertEqual('꼭짓점을',scenes[9]['cues'][1]['spokenKo'])
        for key in ('title','titleEn'):
            self.assertLessEqual(len(self.plan[key]),100)
            self.assertEqual(self.plan[key].count('#'),5)

    def test_word_and_shot_drift(self):
        for key,bad in (('shot','G1'),('spokenKo','라가'),('id',30)):
            plan = deepcopy(self.plan)
            plan['lines'][28][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                b.paragraphs(plan)

    def test_edited_crops_and_original_packet_clock(self):
        for name,start,stop,x,equal in [('G1',12744,13061,500,126),('G2',3678,3956,480,105),
                                        ('G3',12372,12705,500,154)]:
            shot = self.plan['gameShots'][name]
            cut, = shot['cuts']
            self.assertEqual([start,stop],cut['sourceFrames'])
            self.assertEqual([x,232,778,778],cut['viewport'])
            self.assertEqual(cut['window'],name+'b')
            self.assertEqual([1,60000],cut['timeBase'])
            self.assertEqual(self.log['clock']['packetPts'][start:stop],cut['pts'])
            self.assertEqual(equal,len(self.log['shots'][name+'b']['adjacentEqualCrops']))
            self.assertEqual(shot['frames'],stop-start)
            anchor, = shot['anchors']
            self.assertIn(anchor['sourceFrame'],self.review['sheets'][name+'b']['samples'])
            self.assertEqual(cut['pts'][anchor['sourceFrame']-start],anchor['sourcePts'])
            self.assertTrue(shot['holdNativeRepeats'] and shot['trimAfterVoice'] and anchor['sampleOnly'])
            self.assertFalse(shot['sourceAudio'] or shot['publicApproval'] or shot['finalIntervalsSelected'])
        label = self.plan['gameShots']['G3']['overlay']
        self.assertTrue(label['fromFirstFrame'] and label['untilCut'])
        self.assertEqual(('버튼을 그리기 전','Before the button'),(label['ko'],label['en']))
        self.assertEqual('D8',self.plan['gameShots']['G2']['cornerDemo'])

    def test_wide_source_and_bad_pts(self):
        review = deepcopy(self.review)
        review['sampledShotPreference']['G2'] = 'G2'
        with self.assertRaises(ValueError):
            b.games(self.plan,review,self.log)
        log = deepcopy(self.log)
        log['shots']['G2b']['pts'][23] += 1
        with self.assertRaises(ValueError):
            b.games(self.plan,self.review,log)

    def test_cover_from_tight_same_frame(self):
        cover = self.plan['coverCandidate']
        self.assertEqual((12984,12996984,'G1b'),(cover['frame'],cover['pts'],cover['shot']))
        self.assertFalse(cover['selected'] or cover['useWideCover'])
        wide = self.log['shots']['cover']
        wrong = wide['pixels'][cover['frame']-wide['firstFrame']]
        for key,value in [('rgbSha',wrong),('shot','cover'),('useWideCover',True),('frame',12983)]:
            copy = deepcopy(self.review)
            copy['coverCandidate'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                b.cover(copy,self.log)

    def test_native_and_guide_limits(self):
        tests = self.docs[b.PILOT]['experiments']
        self.assertEqual(15,len(tests))
        self.assertEqual([j for t in tests.values() for _,_,j in t['keys']],list(range(208)))
        self.assertFalse(any(t['guideVerified'] for t in tests.values()))
        guide = self.plan['guide']
        self.assertFalse(guide['verifiedRenderedGuide'])
        self.assertEqual(guide['focusXYXY'],[25,35,49,49])
        self.assertEqual([(a['cue'],a['firstModelTick']) for a in guide['anchors']],[(34,10),(38,9)])
        self.assertTrue(all(d['guideTrialRequired'] and d['guide']['ko'].endswith('?')
                            and d['guide']['en'].endswith('?') for d in self.plan['experiments']))
        for i in (125,156,207):
            pilot = deepcopy(self.pilot)
            pilot['checks'][i]['readback'][0] = '0'*64
            with self.subTest(serial=i), self.assertRaises(ValueError):
                b.parts(self.plan,pilot)

    def test_bridges_are_for_narration_only(self):
        link,pilot,trial = (self.docs[path] for path in (b.LINK,b.PILOT,b.TRIAL))
        self.assertEqual(link['originalPlan'],self.pilot['inputs']['plan'])
        self.assertEqual(b.signature(self.plan),pilot['planSha'])
        self.assertEqual(b.signature(pilot),trial['pilotSha'])
        self.assertEqual(b.signature(link),trial['sha256'])
        self.assertEqual(pilot['rawPilot']['sha256'],b.studies.PROOF[118])
        self.assertEqual([Path(x['path']).name for x in trial['extra']],
                         ['G1b-detail.jpg','G2b-detail.jpg','G3b-detail.jpg'])
        self.assertFalse(any(self.plan[k] for k in ('voiceTimed','finalCapture','publicUseConfirmed',
                                                   'sourceAudio','humanApproved','uploaded')))
        self.assertTrue(all(not x['humanApproved'] for x in self.docs.values()))


if __name__=='__main__':
    unittest.main()
