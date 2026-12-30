"""CPU-only checks. No ASR calls or file writes."""
import unittest
from unittest.mock import patch

import numpy as np

import readback130 as rb


def example(scene):
    tokens = scene['text'].split()
    return dict(text=scene['text'],words=[dict(text=t,timestamp=[i/10,(i+1)/10])
                                         for i,t in enumerate(tokens)])


class Tests(unittest.TestCase):
    def setUp(self):
        self.scenes = rb.voice.paragraphs(rb.read(rb.voice.field.STORY)['lines'])
        self.first = self.scenes[0]

    def test_21_shots_60_whole_cues_in_order(self):
        mapped = []
        for scene in self.scenes:
            raw = example(scene)
            cues,words = rb.align(scene,raw,len(raw['words'])*2400)
            mapped.extend(c['id'] for c in cues)
            self.assertEqual(cues[0]['start48'],0)
            self.assertEqual(cues[-1]['end48'],len(words)*4800)
            for cue,line in zip(cues,scene['cues'],strict=True):
                a,b = cue['firstWord'],cue['afterWord']
                self.assertEqual(''.join(w[0] for w in words[a:b]),rb.speech.clean(line['ko']))
                self.assertEqual((cue['start48'],cue['end48']),(4800*a,4800*b))
        self.assertEqual(mapped,list(range(1,61)))

    def test_no_intra_word_split_even_if_text_agrees(self):
        raw = example(self.first)
        raw['words'] = [dict(text=self.first['text'],timestamp=[0,1])]
        with self.assertRaisesRegex(ValueError,'whole words'):
            rb.align(self.first,raw,24000)

    def test_mismatch_in_word_or_in_transcript(self):
        for target in ('text','word'):
            raw = example(self.first)
            (raw if target=='text' else raw['words'][1])['text'] = '다른 단어'
            with self.assertRaisesRegex(ValueError,'differs'):
                rb.align(self.first,raw,72000)

    def test_ambiguous_score_and_invalid_timestamps(self):
        changes = [dict(timestamp=v) for v in ([0,.2],[.2,.2],[.20,.19],[None,.3],
                                               [float('nan'),.3],[.1,.100001],[.1,30])]
        changes += [dict(confidence=.4),dict(score=None),dict(probability=1.5)]
        for change in changes:
            with self.subTest(change=change),self.assertRaises(ValueError):
                raw = example(self.first)
                raw['words'][1].update(change)
                rb.align(self.first,raw,72000)

    def test_nonzero_natural_gap_is_never_distributed(self):
        raw = example(self.first)
        pivot = len(self.first['cues'][0]['ko'].split())
        for i,w in enumerate(raw['words'][pivot:],pivot):
            w['timestamp'] = [(i+8)/10,(i+9)/10]
        cues,_ = rb.align(self.first,raw,96000)
        self.assertEqual(cues[1]['start48']-cues[0]['end48'],38400)

    def test_level_join_and_pause_at_real_edges(self):
        def take(i,db):
            return dict(id=i,activeMedianDb=db,firstActiveMs=40,lastActiveMs=1900,
                        samples48=96000,tailOk=True,clip=0,secondMinusFirst=0,
                        drops=[],longGaps=[],holds=[])
        rows = [take(1,-21),take(2,-24),take(3,-24)]
        rows[-1].update(firstActiveMs=640,secondMinusFirst=-5.1,tailOk=False)
        a,b = rb.compare(rows)
        self.assertEqual((a['naturalGapMs'],a['holds']),(140,['joinLevel']))
        self.assertEqual((b['naturalGapMs'],b['holds']),(740,['joinGap']))
        self.assertEqual(rows[2]['holds'],['tail','decline'])

    def test_quiet_phrase_is_not_removed_as_silence(self):
        wave = np.full(5*48000,5000,dtype='<i2')
        spans = [('말',0,120000)]
        self.assertFalse(rb.drops(wave.tobytes(),spans))
        wave[2*48000:3*48000] = 300
        self.assertTrue(rb.drops(wave.tobytes(),spans))
        self.assertFalse(rb.drops(wave.tobytes(),[('앞',0,48000),('뒤',72000,120000)]))

    def test_pending_or_wrong_identity_never_runs(self):
        with patch.object(rb,'transcribe') as launch:
            for bundle in (None,('folder',{}, {}, {'n':130})):
                with self.assertRaisesRegex(ValueError,'fingerprint'):
                    rb.once('unverified',bundle)
            launch.assert_not_called()

    def test_audit_keeps_unresolved_shot_out_of_timing(self):
        root = rb.Path('mock')
        v = dict(items=[],needsReview=['s21'])
        report = dict(complete=True,sceneCount=21,scenes=[])
        files = {root/'voice.asr-review.json':report}
        for scene in self.scenes:
            k = scene['id']
            raw = example(scene)
            raw.update(scene=k,audio_sha256=k)
            files[root/'asr'/(k+'.json')] = raw
            report['scenes'].append(dict(scene=k,expected='',recognized=raw['text'],audio_sha256=k,
                acousticChecks=dict(duration=3,sampleRate=24000,endingHeuristicPassed=True)))
            v['items'].append(dict(id=k,shot=scene['shot'],file=k,asrFile=k,asrSha=k,sha256=k,
                                   samples=144000,asrSamples=72000))
        files[root/'asr/s02.json']['words'][0]['timestamp'] = [0,0]
        flags = dict(firstActiveMs=60,lastActiveMs=2900,overlapsOrInvalid=[],
                     clip=0,activeMedianDb=-22,secondMinusFirst=0)
        with (patch.object(rb,'read',side_effect=files.__getitem__),
              patch.object(rb,'sha',return_value='pin'), patch.object(rb,'pcm',return_value=b''),
              patch.object(rb.speech,'flags',side_effect=lambda *args:flags.copy())):
            out = rb.audit(root,dict(scenes=self.scenes),v,dict(n=130))
        self.assertEqual(out['needsReview'],['s02','s21'])
        self.assertEqual(len(out['joins']),20)
        self.assertEqual(out['mapped'],[1,2,*range(6,61)])
        self.assertFalse(out['allBoundaries'] or out['accepted'] or out['consolidated'])


if __name__=='__main__':
    unittest.main()
