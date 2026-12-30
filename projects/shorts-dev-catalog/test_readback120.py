"""CPU-only metadata and synthetic word/level cases. No model, files or worker."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import revised_readback as original
import revised_voice
import readback120 as rb


class Blind120(unittest.TestCase):
    def setUp(self):
        b = rb.voice.b
        draft = b.tokens.load(rb.P/'drafts/120-lesson-v3.json',b.tokens.DRAFT)
        self.doc = dict(n=120,scenes=b.paragraphs(draft),adapter=rb.PINS[rb.P/'voice120.py'])
        self.meta = dict(n=120,driver=rb.sha(rb.DRIVER),voice='a'*64)
        self.root = b.HOME/('vox-'+rb.voice.digest(self.doc)[:16])/'asr'
        self.result = dict(items=[],needsReview=[],independentAsr=False,cueTimes=False,listened=False,approved=False)
        report = dict(complete=True,sceneCount=19,scenes=[])
        self.files = {self.root/'voice.asr-review.json':report}
        for s in self.doc['scenes']:
            k = s['id']
            self.files[self.root/'asr'/(k+'.json')] = dict(scene=k,text=s['text'],audio_sha256=k,
                words=[dict(text=t,timestamp=[i/10,(i+1)/10]) for i,t in enumerate(s['text'].split())])
            report['scenes'].append(dict(scene=k,expected='',recognized=s['text'],audio_sha256=k,
                acousticChecks=dict(duration=4,sampleRate=24000,endingHeuristicPassed=True)))
            self.result['items'].append(dict(file=k,asrFile=k,asrSha=k,sha256=k,samples=192000,asrSamples=96000))
        self.bundle = (self.root,self.doc,self.result,self.meta)

    def audit(self):
        def flags(*_):
            return dict(firstActiveMs=40,lastActiveMs=3900,overlapsOrInvalid=[],clip=0,
                        activeMedianDb=-22,secondMinusFirst=0)
        with (patch.object(rb._reader,'read',side_effect=self.files.__getitem__),
              patch.object(rb._reader,'sha',return_value='pin'),patch.object(rb._reader,'pcm',return_value=b''),
              patch.object(rb._reader,'speech',SimpleNamespace(flags=flags))):
            return rb.audit(*self.bundle)

    def test_original_is_unchanged(self):
        self.assertIs(original.voice,revised_voice)
        self.assertNotIn(120,original.voice.LOCKS)
        self.assertEqual(original.DRIVER,Path(original.__file__))
        self.assertIsNot(rb._reader,original)
        self.assertIs(rb._reader.voice,rb.voice)
        self.assertEqual(rb._reader.DRIVER,rb.DRIVER)

    def test_complete_mapping_does_not_grant_approval(self):
        out = self.audit()
        self.assertEqual(out['mapped'],list(range(1,69)))
        self.assertTrue(out['allBoundaries'])
        self.assertEqual(len(out['joins']),18)
        self.assertFalse(out['needsReview'] or out['joinHolds'] or out['listened'] or out['accepted'])

    def test_holds_are_retained(self):
        self.result['needsReview'] = ['s19']
        self.files[self.root/'asr/s01.json']['words'][0]['timestamp'] = [0,0]
        self.files[self.root/'asr/s02.json']['words'][0]['confidence'] = .79
        self.files[self.root/'voice.asr-review.json']['scenes'][2]['acousticChecks']['endingHeuristicPassed'] = False
        out = self.audit()
        self.assertEqual(out['needsReview'],['s01','s02','s03','s19'])
        self.assertFalse(out['allBoundaries'])
        self.assertEqual(out['mapped'][0],7)
        self.assertEqual(out['items'][2]['holds'],['tail'])

    def test_reject_prompt(self):
        self.files[self.root/'voice.asr-review.json']['scenes'][0]['expected'] = '힌트'
        with self.assertRaises(ValueError):
            self.audit()

    def test_wrong_or_changed_job_never_launches(self):
        with (patch.object(rb._reader,'once') as launch,patch.object(rb._reader,'inputs',return_value=self.bundle)):
            self.assertEqual(rb.inputs(),self.bundle)
            with self.assertRaises(ValueError):
                rb.inputs(115)
            with self.assertRaises(ValueError):
                rb.once('stale',self.bundle)
            self.result['approved'] = True
            with self.assertRaises(ValueError):
                rb.once(rb.voice.digest(self.meta),self.bundle)
            launch.assert_not_called()


if __name__=='__main__':
    unittest.main()
