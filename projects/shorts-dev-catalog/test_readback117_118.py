"""Blind audit contract for both episode locks with synthetic words and levels."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import revised_readback as original
import revised_voice
import readback117_118 as rb


def fixture(n):
    b = rb.voice.binding(n)
    draft = rb.voice.read(rb.P/f'drafts/{n}-lesson-v2.json')
    if n==118:
        draft['lines'] = b.reviewed_lines(draft)
    doc = dict(n=n,scenes=b.paragraphs(draft),planSha=rb.voice.PINS[n][0],adapter=rb.PINS[rb.VOICE])
    meta = dict(n=n,plan=doc['planSha'],driver=rb.sha(rb.DRIVER),voice='a'*64)
    root = rb.voice.destination(doc)/'asr'
    result = dict(n=n,fingerprint=rb.voice.digest(doc),items=[],needsReview=[],independentAsr=False,
                  cueTimes=False,listened=False,approved=False)
    report = dict(complete=True,sceneCount=len(doc['scenes']),scenes=[])
    files = {root/'voice.asr-review.json':report}
    for scene in doc['scenes']:
        key,text = scene['id'],scene['text']
        words = [dict(text=t,timestamp=[i/10,(i+1)/10]) for i,t in enumerate(text.split())]
        files[root/'asr'/(key+'.json')] = dict(scene=key,text=text,audio_sha256=key,words=words)
        report['scenes'].append(dict(scene=key,expected='',recognized=text,audio_sha256=key,
            acousticChecks=dict(duration=4,sampleRate=24000,endingHeuristicPassed=True)))
        result['items'].append(dict(file=key,asrFile=key,asrSha=key,sha256=key,samples=192000,asrSamples=96000))
    return (root,doc,result,meta),files


def audit(bundle,files,quiet=None):
    def flags(path,_):
        return dict(firstActiveMs=40,lastActiveMs=3900,overlapsOrInvalid=[],clip=0,
                    activeMedianDb=-26 if path.name==quiet else -22,secondMinusFirst=0)
    with (patch.object(rb._reader,'read',side_effect=files.__getitem__),
          patch.object(rb._reader,'sha',return_value='pin'),patch.object(rb._reader,'pcm',return_value=b''),
          patch.object(rb._reader,'speech',SimpleNamespace(flags=flags))):
        return rb.audit(*bundle)


class BlindShots(unittest.TestCase):
    def test_original_is_unchanged(self):
        self.assertIs(original.voice,revised_voice)
        self.assertEqual(set(original.voice.LOCKS),{115,116})
        self.assertEqual(original.DRIVER,Path(original.__file__))
        self.assertIsNot(rb._reader,original)
        self.assertIs(rb._reader.voice,rb.voice)
        self.assertEqual(rb._reader.DRIVER,rb.DRIVER)

    def test_complete_whole_word_mapping_never_grants_approval(self):
        for n,count,joins in [(117,71,18),(118,67,17)]:
            bundle,files = fixture(n)
            out = audit(bundle,files)
            self.assertEqual(out['mapped'],list(range(1,count+1)))
            self.assertEqual(len(out['joins']),joins)
            self.assertTrue(out['allBoundaries'])
            self.assertFalse(out['needsReview'] or out['joinHolds'] or out['listened']
                             or out['consolidated'] or out['accepted'])
            self.assertEqual(out['items'][0]['cues'][0]['start48'],0)
            if n==118:
                s = out['items'][8]
                self.assertEqual(s['expected'],'선을 따라가 볼까요? 연에서 점 하나를 놓치면요?')
                self.assertEqual([c['id'] for c in s['cues']],[29,30])
                self.assertEqual(s['cues'][1]['start48'],14400)

    def test_stop_on_ambiguous_words_or_tails_and_join_changes(self):
        for n in (117,118):
            bundle,files = fixture(n)
            root,doc,result,_ = bundle
            last = doc['scenes'][-1]['id']
            result['needsReview'] = [last]
            files[root/'asr/s01.json']['words'][0]['timestamp'] = [0,0]
            files[root/'asr/s02.json']['words'][0]['confidence'] = .79
            files[root/'voice.asr-review.json']['scenes'][2]['acousticChecks']['endingHeuristicPassed'] = False
            out = audit(bundle,files,quiet='s04')
            self.assertEqual(out['needsReview'],['s01','s02','s03',last])
            self.assertEqual(out['joinHolds'],['s04','s05'])
            self.assertFalse(out['allBoundaries'])
            self.assertEqual(out['mapped'][0],doc['scenes'][2]['cues'][0]['id'])
            self.assertEqual(out['items'][2]['holds'],['tail'])

    def test_joined_word_crossing_cue_boundary_is_not_split(self):
        bundle,files = fixture(118)
        words = files[bundle[0]/'asr/s09.json']['words']
        words[2:4] = [dict(text=words[2]['text']+words[3]['text'],timestamp=[.2,.4])]
        out = audit(bundle,files)
        self.assertEqual(out['needsReview'],['s09'])
        self.assertEqual(out['items'][8]['cues'],[])
        self.assertFalse(out['allBoundaries'])

    def test_reject_prompts_and_stale_or_different_recordings(self):
        for n in (117,118):
            bundle,files = fixture(n)
            root,doc,result,meta = bundle
            files[root/'voice.asr-review.json']['scenes'][0]['expected'] = '힌트'
            with self.assertRaises(ValueError):
                audit(bundle,files)
            with (patch.object(rb._reader,'once') as launch,
                  patch.object(rb._reader,'inputs',return_value=bundle) as args):
                self.assertEqual(rb.inputs(n),bundle)
                with self.assertRaises(ValueError):
                    rb.inputs(235-n)
                with self.assertRaises(ValueError):
                    rb.once('stale',bundle)
                args.return_value = (root.parent,doc,result,meta)
                with self.assertRaises(ValueError):
                    rb.once(rb.voice.digest(meta),bundle)
                args.return_value = bundle
                result['approved'] = True
                with self.assertRaises(ValueError):
                    rb.once(rb.voice.digest(meta),bundle)
                launch.assert_not_called()


if __name__=='__main__':
    unittest.main()
