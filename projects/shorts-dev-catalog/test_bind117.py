"""Forza narration proposal tests. No media reads, reservation or writes."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import bind117 as b


class ExposureBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft = b.read(b.states.DRAFT)
        cls.raw = b.read(b.RAW)
        cls.note,cls.log,_ = b.observation(cls.draft)
        cls.proof = list(b.cards())[-1][1]

    def test_preview_is_metadata_only(self):
        original = Path.open
        def text_only(path,mode='r',*args,**kwargs):
            self.assertIn(mode,('r','rb'))
            self.assertIn(path.suffix,('.py','.txt','.json','.jsonl','.cs','.meta','.uproject'))
            return original(path,mode,*args,**kwargs)
        with patch.object(Path,'open',text_only), patch.object(b,'reserve') as acquire:
            docs = b.build()
            files = b.inventory()
        acquire.assert_not_called()
        plan,proof,trial = docs[b.PLAN],docs[b.PILOT],docs[b.TRIAL]
        self.assertEqual(plan['lines'],self.draft['lines'])
        self.assertEqual(b.signature(plan),proof['planSha'])
        self.assertEqual(b.signature(proof),trial['pilotSha'])
        self.assertEqual(b.signature(docs[b.LINK]),trial['sha256'])
        self.assertEqual(self.raw['inputs']['plan'],proof['originalPilotPlan'])
        self.assertEqual(plan['guideEvidence']['cards'],b.read(b.states.REVIEW)['versions'][-1][1])
        self.assertEqual([x['id'] for x in plan['guideEvidence']['beforeResult']],[49,61,62])
        self.assertEqual(docs[b.LINK]['pending']['poses'],960)
        self.assertEqual(files[b.GAME/'game.mp4'],self.note['source'])
        self.assertEqual(sum(p.name.startswith('panel-') for p in files),33)
        self.assertTrue(all(p.is_file() for p in files))
        self.assertFalse(any(plan[k] for k in ('fullListening','humanApproved','finalCapture','voiceTimed',
                           'publicUseConfirmed','uploaded','coverSelected','finalIntervalsSelected','sourceAudio')))

    def test_take_boundaries(self):
        takes = b.paragraphs(self.draft)
        self.assertEqual([s['id'] for s in takes],[f's{i:02}' for i in range(1,20)])
        self.assertEqual([s['shot'] for s in takes if s['shot'].startswith('G')],['G1','G2','G3'])
        self.assertEqual([c for s in takes for c in s['cues']],self.draft['lines'])
        broken = deepcopy(self.draft)
        broken['lines'][31]['shot'] = 'D8'
        with self.assertRaises(ValueError):
            b.paragraphs(broken)

    def test_windows_use_native_pts_and_only_one_left_car(self):
        shots = b.games(self.draft,self.note,self.log)
        self.assertEqual(list(shots),['G1','G2','G3'])
        for name,tag,x,n,frame in [('G1','G1',420,360,29143),('G2','G2',420,360,36637),
                                   ('G3','G3c',260,420,23394)]:
            part = shots[name]
            cut, = part['cuts']
            anchor, = part['anchors']
            self.assertEqual((tag,x,n,[1,15360]),(cut['window'],cut['viewport'][0],part['frames'],cut['timeBase']))
            self.assertEqual((frame,frame*256),(anchor['sourceFrame'],anchor['sourcePts']))
            self.assertEqual(cut['pts'],self.log['shots'][name]['pts'])
            self.assertTrue(part['trimAfterVoice'] and not part['publicApproval'])
        self.assertEqual(shots['G3']['pointerFrames'],[23394,23585])

    def test_reject_wrong_crop_or_skipped_time(self):
        wrong = deepcopy(self.note)
        wrong['sampledShotPreference']['G3'] = 'G3'
        with self.assertRaises(ValueError):
            b.games(self.draft,wrong,self.log)
        log = deepcopy(self.log)
        log['shots']['G3c']['pts'][8] += 256
        with self.assertRaises(ValueError):
            b.games(self.draft,self.note,log)

    def test_guides_match_the_correct_trial(self):
        tests = b.parts(self.draft,self.raw,self.proof)
        self.assertEqual([j for r in tests.values() for _,_,j in r['keys']],list(range(134)))
        self.assertEqual(tests['D10']['guidePairs'][-1],[46,True,78,72])
        self.assertEqual([row[2] for row in tests['D15']['guidePairs'][:4]],[116,116,116,121])
        for cue,bad in ((46,82),(64,121)):
            wrong = deepcopy(self.proof)
            next(r for r in wrong['rows'] if r['cue']==cue and not r['spoken'])['frame'] = bad
            with self.assertRaises(ValueError):
                b.parts(self.draft,self.raw,wrong)

    def test_observation_still_available_after_plan_creation(self):
        with patch.object(b.windows,'pending',side_effect=AssertionError('pre-lock only')), \
             patch.object(b.windows,'prepare',side_effect=AssertionError('pre-lock only')):
            note,log,_ = b.observation(self.draft)
        self.assertEqual(note,self.note)
        self.assertEqual(log,self.log)


if __name__=='__main__':
    unittest.main()
