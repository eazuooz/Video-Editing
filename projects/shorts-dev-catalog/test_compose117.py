"""Synthetic boundaries for interface tests only. No image, audio or render jobs."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import compose117 as e


def fixture(plan):
    """A deliberately artificial schedule to exercise rounding and guard cases."""
    slots = plan['gameShots']
    starts = {'G1':29047,'G2':36621,'G3':23378}
    cues = []
    cursor = 0
    for line,term in zip(plan['lines'],plan['wordCandidates'],strict=True):
        i,shot = line['id'],line['shot']
        n = 240 if i==70 else 80
        def marker(phrase,delta,index):
            a = cursor+delta
            return dict(phrase=phrase,frame=a,start48=a*800-2,end48=a*800+98,
                        firstWord=index,afterWord=index+1,words=[phrase])
        cue = dict(line,start=cursor,count=n,start48=cursor*800+8,end48=(cursor+n-1)*800-6,
                   captionStart=cursor+1,captionEnd=cursor+n-1,firstWord=0,afterWord=4,
                   anchorFrame=cursor+16,changes=marker(term['phrase'],16,2))
        if i in e.words.FIRST:
            cue.update(firstFrame=cursor+5,firstChange=marker(e.words.FIRST[i],5,1))
        if shot in slots:
            pts = starts[shot]
            cue.update(sourcePts=[(pts+j)*256 for j in range(n)],viewport=slots[shot]['cuts'][0]['viewport'])
            starts[shot] += n
        else:
            end = 0 if i in (32,33) else 40 if i==34 else 59
            cue['clockFrames'] = [min(end,max(0,j-(16 if i==51 else 0))) for j in range(n)]
        cues.append(cue)
        cursor += n
    gate = dict(n=117,plan=e.PLAN,acceptedRaw=True,listened=True,holds=[],reviewed=list(range(1,72)))
    return dict(n=117,plan=e.PLAN,gate=gate,
                sourceAudio=False,localReviewOnly=True,cues=cues,rate=48000,fps=60,
                frames=cursor,samples48=cursor*800-4,paddingSamples=0)


class Exposure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = e._json(e.P/'plans/117.json',e.PLAN)
        cls.job = fixture(cls.plan)
        with patch.object(e.Image,'open',side_effect=AssertionError('no media')):
            cls.model,cls.bank = e.resolve()

    def test_real_inventory_and_layout(self):
        titles,prompt,captions = e.layout(self.plan)
        self.assertLessEqual(max(*titles,prompt),884)
        self.assertEqual(len(captions),71)
        self.assertEqual(captions[11],['한 바퀴의 이십사 분의 일,','십오 도예요.'])
        self.assertEqual(len(self.bank),1094)
        self.assertEqual(len({s.path for s in self.bank.values()}),1094)
        used = {key for route in self.model['bindings'].values() for key in route}
        self.assertTrue(used<=self.bank.keys())
        self.assertEqual(len(used),960+72)
        self.assertEqual(self.model['traceRows'],1818)

    def test_mismatch_before_decode(self):
        with patch.object(Path,'read_bytes',return_value=b'bad'),patch.object(e.Image,'open') as decoder:
            self.assertRaisesRegex(ValueError,'evidence',e.resolve)
            self.assertRaisesRegex(ValueError,'native image',self.bank['missing',0].read)
            decoder.assert_not_called()

    def test_measured_word_boundaries_only(self):
        self.assertEqual(e._validate(self.job),self.plan)
        gate = self.job['gate']
        for changes in (dict(plan='old'),dict(rate=24000),dict(paddingSamples=4),
                        dict(gate=dict(gate,holds=['gap'])),dict(gate=dict(gate,listened=False)),
                        dict(gate=dict(gate,reviewed=list(range(1,71)))),
                        dict(sourceAudio=True),dict(localReviewOnly=False)):
            self.assertRaises(ValueError,e._validate,dict(self.job,**changes))
        for i,changes in [(1,dict(sourceAudio=True)),(2,dict(ko='new')),(8,dict(start=3)),
                          (29,dict(viewport=[260,0,1080,1080])),(70,dict(window='G3')),
                          (31,dict(sourceFrame=1)),
                          (50,dict(firstFrame=1)),(61,dict(firstChange=None)),(62,dict(firstFrame=True)),
                          (64,dict(anchorFrame=0)),(71,dict(changes=None))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(changes)
            with self.subTest(i=i,changes=changes):
                self.assertRaises(ValueError,e._validate,job)
        for field in (dict(phrase='다른 말'),dict(firstWord=0,afterWord=1),dict(end48=0),dict(frame=2)):
            job = deepcopy(self.job)
            job['cues'][48]['changes'].update(field)
            self.assertRaises(ValueError,e._validate,job)

    def test_continuous_game_and_addressed_events(self):
        for i in (1,30,71):
            job = deepcopy(self.job)
            job['cues'][i-1]['sourcePts'][2]+=256
            self.assertRaisesRegex(ValueError,'Discontinuous',e._validate,job)
        for shot in self.plan['gameShots']:
            job = deepcopy(self.job)
            for cue in job['cues']:
                if cue['shot']==shot:
                    cue['sourcePts'] = [x+256 for x in cue['sourcePts']]
            self.assertRaisesRegex(ValueError,'Missed game event',e._validate,job)

    def test_no_skips_loops_or_early_double_speed(self):
        for i,t,bad in [(4,11,10),(6,11,61),(7,11,True),(23,0,30),(32,-1,1),(33,-1,1),
                        (34,-1,41),(37,-1,60),(67,-1,60)]:
            cue = deepcopy(self.job['cues'][i-1])
            cue['clockFrames'][t] = bad
            self.assertRaises(ValueError,e._demo,cue)
        cue = deepcopy(self.job['cues'][50])
        cue['clockFrames'] = cue['clockFrames'][1:]+[59]
        self.assertRaisesRegex(ValueError,'speed word',e._demo,cue)
        self.assertRaises(ValueError,e._demo,dict(cue,clockFrames=[0]*cue['count']))
        for i in (10,16,20,56,61,64):
            e._demo(dict(self.job['cues'][i-1],clockFrames=[30]*40+[60]*40))

    def editor(self,game=None):
        with patch.object(e,'resolve',return_value=(self.model,self.bank)):
            return e.Composer(self.job,game=game)

    def test_actual_guide_inputs_and_separate_reveals(self):
        editor = self.editor()
        def sample(i,dt):
            cue = self.job['cues'][i-1]
            editor._panel(cue,cue['start']+dt)
        with patch.object(e.Native,'read',autospec=True,side_effect=lambda f:f.path.name), \
             patch.object(e.guides,'panel',return_value=Mock(mode='RGB',size=(984,984))) as draw:
            for i in (45,46):
                sample(i,15)
                sample(i,16)
            self.assertEqual([c.args[0] for c in draw.call_args_list],['00078.png']*4)
            self.assertEqual([c.kwargs['wrong'] for c in draw.call_args_list],[None]+['00072.png']*3)
            for i in (49,61,62):
                for dt in (4,5,16):
                    sample(i,dt)
                self.assertEqual([(c.args[2],c.kwargs['first']) for c in draw.call_args_list[-3:]],
                                 [(False,False),(False,True),(True,True)])
            for dt in (15,16,17):
                sample(51,dt)
            self.assertEqual([c.args[1]['tick'] for c in draw.call_args_list[-3:]],[0,0,1])
            sample(64,15)
            sample(64,16)
            sample(64,16)
            self.assertEqual([c.args[0] for c in draw.call_args_list[-2:]],['00116.png','00121.png'])

    def test_game_pointer_and_clean_pair(self):
        reader = Mock(return_value=Mock(mode='RGB',size=(1080,1080)))
        editor = self.editor(reader)
        cue = self.job['cues'][69]
        with patch.object(e.cut,'label') as label,patch.object(e.cut,'captioned') as captioned:
            for frame in (23393,23394,23584,23585):
                pair = editor.pair(cue['start']+frame-23378)
                reader.assert_called_with('G3',frame*256)
                self.assertEqual(label.call_args.args[1]==e.POINTER,23394<=frame<23585)
                pair.paste.assert_called_with(reader.return_value.resize.return_value,e.PANEL)
                pair.reset_mock()
            editor.frame(0,captioned=False)
            pair.paste.assert_any_call('black',e.TILE)
            pair.crop.assert_called_with(e.CLEAN)
            editor.frame(1)
            captioned.assert_called_with(pair)
            for n in (-1,True,.5,self.job['frames']):
                self.assertRaisesRegex(ValueError,'Frame out',editor.pair,n)
            reader.return_value.size=(1920,1080)
            self.assertRaisesRegex(ValueError,'viewport',editor.pair,0)


if __name__=='__main__':
    unittest.main()
