"""TABS ASR tests. Synthetic words and levels, no files created or workers invoked."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import revised_readback as original
import revised_voice
import readback119 as rb


def fixture():
    v = rb.voice
    b = v.binding(119)
    doc = dict(n=119,scenes=b.paragraphs(v.read(b.PLAN)),planSha=v.PINS[119][0],adapter=rb.PINS[rb.VOICE])
    meta = dict(n=119,plan=doc['planSha'],driver=rb.sha(rb.DRIVER),voice='a'*64)
    root = v.destination(doc)/'asr'
    result = dict(n=119,fingerprint=v.digest(doc),items=[],needsReview=[],independentAsr=False,
                  cueTimes=False,listened=False,approved=False)
    report = dict(complete=True,sceneCount=len(doc['scenes']),scenes=[])
    files = {root/'voice.asr-review.json':report}
    for scene in doc['scenes']:
        k,text = scene['id'],scene['text']
        words = [dict(text=t,timestamp=[i/10,(i+1)/10]) for i,t in enumerate(text.split())]
        files[root/'asr'/(k+'.json')] = dict(scene=k,text=text,audio_sha256=k,words=words)
        report['scenes'].append(dict(scene=k,expected='',recognized=text,audio_sha256=k,
            acousticChecks=dict(duration=4,sampleRate=24000,endingHeuristicPassed=True)))
        result['items'].append(dict(id=k,shot=scene['shot'],file=f'native/{k}.wav',
            asrFile=f'asr/chunks/{k}-scene.wav',asrSha=k,sha256=k,samples=192000,asrSamples=96000))
    return (root,doc,result,meta),files


def audit(bundle,files,quiet=None):
    def flags(path,_):
        return dict(firstActiveMs=40,lastActiveMs=3900,overlapsOrInvalid=[],clip=0,
                    activeMedianDb=-26 if path.name==quiet else -22,secondMinusFirst=0)
    with (patch.object(rb._reader,'read',side_effect=files.__getitem__),
          patch.object(rb._reader,'sha',return_value='pin'),patch.object(rb._reader,'pcm',return_value=b''),
          patch.object(rb._reader,'speech',SimpleNamespace(flags=flags))):
        return rb.audit(*bundle)


class TABSReadback(unittest.TestCase):
    def test_private_reader(self):
        self.assertIs(original.voice,revised_voice)
        self.assertEqual(set(original.voice.LOCKS),{115,116})
        self.assertEqual(original.DRIVER,Path(original.__file__))
        self.assertIsNot(rb._reader,original)
        self.assertIs(rb._reader.voice,rb.voice)
        self.assertEqual(rb._reader.DRIVER,rb.DRIVER)

    def test_intact_passages_and_final_comparison(self):
        out = audit(*fixture())
        self.assertEqual(out['mapped'],list(range(1,68)))
        self.assertEqual(len(out['joins']),17)
        self.assertTrue(out['allBoundaries'])
        self.assertFalse(out['needsReview'] or out['joinHolds'] or out['listened']
                         or out['consolidated'] or out['accepted'])
        last = out['items'][-1]
        self.assertEqual((last['id'],last['shot'],last['expected']),('s18','G3','쓰러진 병사들, 다리 방향이 다르죠?'))
        self.assertEqual([(c['id'],c['start48']) for c in last['cues']],[(66,0),(67,9600)])

    def test_flag_ambiguous_words_tails_joins_and_voice_holds(self):
        bundle,files = fixture()
        root,doc,result,_ = bundle
        result['needsReview'] = ['s18']
        files[root/'asr/s01.json']['words'][0]['timestamp'] = [0,0]
        files[root/'asr/s02.json']['words'][0]['confidence'] = .79
        files[root/'voice.asr-review.json']['scenes'][2]['acousticChecks']['endingHeuristicPassed'] = False
        out = audit(bundle,files,quiet='s04-scene.wav')
        self.assertEqual(out['needsReview'],['s01','s02','s03','s18'])
        self.assertEqual(out['joinHolds'],['s04','s05'])
        self.assertFalse(out['allBoundaries'])
        self.assertEqual(out['mapped'][0],doc['scenes'][2]['cues'][0]['id'])
        self.assertEqual(out['items'][2]['holds'],['tail'])

    def test_no_word_interpolation_at_cues_66_and_67(self):
        bundle,files = fixture()
        words = files[bundle[0]/'asr/s18.json']['words']
        words[1:3] = [dict(text=words[1]['text']+words[2]['text'],timestamp=[.1,.3])]
        out = audit(bundle,files)
        self.assertEqual(out['needsReview'],['s18'])
        self.assertEqual(out['items'][-1]['cues'],[])
        self.assertFalse(out['allBoundaries'])

    def test_reject_prompts_stale_key_and_different_recordings(self):
        bundle,files = fixture()
        root,doc,result,meta = bundle
        files[root/'voice.asr-review.json']['scenes'][0]['expected'] = '힌트'
        with self.assertRaises(ValueError):
            audit(bundle,files)
        with (patch.object(rb._reader,'once') as launch,patch.object(Path,'glob',return_value=[]) as glob,
              patch.object(rb._reader,'inputs',return_value=bundle) as args):
            self.assertEqual(rb.inputs(),bundle)
            with self.assertRaises(ValueError):
                rb.inputs(118)
            with self.assertRaises(ValueError):
                rb.once('stale',bundle)
            args.return_value = (root.parent,doc,result,meta)
            with self.assertRaises(ValueError):
                rb.once(rb.voice.digest(meta),bundle)
            args.return_value = bundle
            glob.return_value = [rb.P/'voice-settings/119-vox-prior.json']
            with self.assertRaises(ValueError):
                rb.inputs()
            glob.return_value = []
            result['items'][0]['file'] = 'native/s02.wav'
            with self.assertRaises(ValueError):
                rb.inputs()
            result['items'][0]['file'] = 'native/s01.wav'
            result['approved'] = True
            with self.assertRaises(ValueError):
                rb.once(rb.voice.digest(meta),bundle)
            launch.assert_not_called()


if __name__=='__main__':
    unittest.main()
