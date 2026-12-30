"""No drawing, capture, decoding, speech or editing jobs. Real text receipts, synthetic clock."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import compose118 as e


def fixture(plan):
    pos = {shot:spec['anchors'][0]['sourceFrame']-16 for shot,spec in plan['gameShots'].items()}
    cues = []
    start = 0
    for line in plan['lines']:
        i,shot = line['id'],line['shot']
        def mark(word,delta,k):
            f = start+delta
            return dict(phrase=word,frame=f,start48=f*800-4,end48=f*800+86,
                        words=[word.replace(' ','')],firstWord=k,afterWord=k+1)
        changes = mark(line['spokenKo'],30 if line['tick']==30 else 16,1)
        c = dict(line,start=start,count=80,start48=800*start+10,end48=800*(start+79)-1,
                 firstWord=0,afterWord=4,changes=changes,anchorFrame=changes['frame'],
                 captionStart=start+1,captionEnd=start+79)
        if i in e.inset.PREDICATE:
            c.update(resultFrame=start+42,resultChange=mark(e.inset.PREDICATE[i],42,2))
        if shot in pos:
            c['sourcePts'] = [1001*(pos[shot]+k) for k in range(80)]
            pos[shot] += 80
        else:
            c['clockFrames'] = [min(t,60) for t in range(80)] if i in e.desk.MOTION else [line['tick']]*80
        cues.append(c)
        start += 80
    return dict(n=118,plan=e.PLAN,fps=60,rate=48000,frames=start,samples48=800*start-2,
                sourceAudio=False,localReviewOnly=True,cues=cues,
                gate=dict(n=118,plan=e.PLAN,reviewed=list(range(1,68)),listened=True,acceptedRaw=True,holds=[]))


class Desk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = e._json(e.binding.PLAN,e.PLAN)
        cls.job = fixture(cls.plan)
        with patch.object(e.Image,'open',side_effect=AssertionError('No media')):
            cls.routes,cls.bank = e.resolve()

    def test_actual_inventory_and_v3_layout(self):
        self.assertEqual(len(self.routes),61*61)
        self.assertEqual(len(self.bank),208+698)
        self.assertEqual(len(set(self.routes.values())),898)
        self.assertNotIn(('extra',0),self.bank)
        self.assertEqual({k for k in self.bank if k[0]=='extra'},set(self.routes.values())-{
            k for k in self.bank if k[0]=='pilot'})
        titles,prompt,caps = e.layout(self.plan)
        self.assertLessEqual(max(*titles,prompt),884)
        self.assertEqual(len(caps),67)
        self.assertEqual(caps[53],['열두 번째 점까지','그린 그림을 줬어요.'])
        self.assertEqual(self.plan,e._validate(self.job))

    def test_hashes_checked_before_decode(self):
        with patch.object(Path,'read_bytes',return_value=b'wrong'),patch.object(e.Image,'open') as decoder:
            self.assertRaisesRegex(ValueError,'evidence',self.bank['extra',470].read)
            self.assertRaisesRegex(ValueError,'evidence',e._validate,self.job)
            decoder.assert_not_called()
        with patch.object(e,'sha',return_value='changed'):
            self.assertRaisesRegex(ValueError,'source',e.resolve)

    def test_clock_and_claims(self):
        gate = self.job['gate']
        for bad in (dict(plan='old'),dict(sourceAudio=True),dict(paddingSamples=100),dict(rate=24000),
                    dict(localReviewOnly=False),dict(gate=dict(gate,holds=['listen'])),
                    dict(gate=dict(gate,listened=False)),dict(gate=dict(gate,reviewed=list(range(1,67))))):
            self.assertRaises(ValueError,e._validate,dict(self.job,**bad))
        for i,bad in [(5,dict(captionStart=0)),(6,dict(ko='new')),(10,dict(changes=None)),
                      (18,dict(sourceAudio=True)),(25,dict(clockFrames=[60]*80)),
                      (35,dict(resultFrame=None)),(32,dict(resultChange=None)),(34,dict(resultFrame=42))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(bad)
            with self.subTest(i=i,bad=bad):
                self.assertRaises(ValueError,e._validate,job)
        for bad in (dict(phrase='다른 말'),dict(words=['모서리가']),dict(firstWord=1,afterWord=2),
                    dict(start48=1),dict(end48=0)):
            job = deepcopy(self.job)
            job['cues'][34]['resultChange'].update(bad)
            self.assertRaises(ValueError,e._validate,job)
        for i,k,t in [(38,2,True),(38,3,1),(44,29,30),(50,30,29),(61,72,61)]:
            c = deepcopy(self.job['cues'][i-1])
            c['clockFrames'][k] = t
            self.assertRaises(ValueError,e._demo,c)

    def test_exact_crops_native_pts_and_flashback(self):
        for i,bad in [(1,dict(viewport=[500,232,1080,1080])),(29,dict(window='G2')),
                      (66,dict(sourceFrame=12772)),(67,dict(sourceSha='foreign'))]:
            job = deepcopy(self.job)
            job['cues'][i-1].update(bad)
            self.assertRaises(ValueError,e._validate,job)
        for i in (1,29,67):
            job = deepcopy(self.job)
            job['cues'][i-1]['sourcePts'][3]+=1001
            self.assertRaisesRegex(ValueError,'Discontinuous',e._validate,job)
        for shot in self.plan['gameShots']:
            job = deepcopy(self.job)
            for c in job['cues']:
                if c['shot']==shot:
                    c['sourcePts'] = [t+1001 for t in c['sourcePts']]
            self.assertRaisesRegex(ValueError,'Missed game event',e._validate,job)
        with patch.object(e.cut,'label'),patch.object(e.ImageDraw,'Draw'),patch.object(e.cut,'text') as draw:
            for i in (66,67):
                e.label(self.plan['lines'][i-1])
                self.assertEqual([r.args[3] for r in draw.call_args_list[-2:]],[e.FLASHBACK,e.FLASHBACK_EN])

    def test_general_guides_fit_both_languages_and_wait_for_results(self):
        measured = set()
        for (i,t),slot in self.routes.items():
            view = e.desk.VIEWS[i]
            if view in (8,9,12):
                continue
            row = self.bank[slot].trace
            for lang in ('ko','en'):
                for heard in (True,False):
                    reached = heard and t>=self.plan['lines'][i-1]['tick']
                    for x,y,w,text,_ in e.notes(row,i,t,reached,lang):
                        if (w,text) not in measured:
                            e.inset.base._box(text,w)
                            measured.add((w,text))
                        self.assertTrue(w/2<=x<=1080-w/2 and 581<=y<=1050)
        def words(i,ready):
            row = self.bank[self.routes[i,60]].trace
            return ' '.join(r[3] for r in e.notes(row,i,60,ready))
        for i,token in [(4,'393,216'),(7,'16,384'),(9,'불투명도'),(12,'65,536'),(13,'58개'),
                        (14,'16,317'),(20,'3 × 3'),(24,'6바이트'),(43,'10.5'),(47,'2개'),
                        (54,'(64, 16)'),(55,'13번째'),(56,'64개'),(59,'38165FD9'),
                        (60,'그림 0바이트'),(61,'48바이트'),(65,'65,584')]:
            self.assertNotIn(token,words(i,False))
            self.assertIn(token,words(i,True))
        self.assertNotIn('120바이트',words(28,True))
        self.assertNotIn('64개',words(55,True))

    def editor(self,game=None):
        with patch.object(e,'resolve',return_value=(self.routes,self.bank)):
            return e.Composer(self.job,game=game)

    def test_all_21_obstructions_use_corrected_fixed_windows(self):
        editor = self.editor()
        c = self.job['cues'][49]
        native = Mock(mode='RGB',size=(1080,1080))
        with patch.object(e.Native,'read',return_value=native),patch.object(e.overlap,'panel',
                          return_value=Mock(mode='RGB',size=(984,984))) as guide:
            for dt in range(61):
                editor._panel(c,c['start']+dt)
            self.assertEqual(len(guide.call_args_list),61)
            calls = [call.args for call in guide.call_args_list]
            self.assertEqual([a[3] for a in calls],list(range(61)))
            self.assertTrue(set(e.overlap.FLAGGED)<={a[1]['serial'] for a in calls})
            self.assertEqual(calls[29][4],())
            self.assertEqual(calls[30][4],('포개 봐도',))
        self.assertFalse(e.overlap.layout(48,60,('둘 다',))['showZero'])
        self.assertFalse(e.overlap.layout(51,60)['showZero'])
        self.assertTrue(e.overlap.layout(51,60,('하나도 없어요',))['showZero'])

    def test_corrected_inset_nouns_are_not_verdicts(self):
        editor = self.editor()
        with patch.object(e.Native,'read',return_value=Mock(mode='RGB',size=(1080,1080))) as read, \
             patch.object(e.inset,'panel',return_value=Mock(mode='RGB',size=(984,984))) as guide:
            for i in (32,35):
                c = self.job['cues'][i-1]
                for dt in (15,16,41,42):
                    editor._panel(c,c['start']+dt)
                gates = [event.args[4] for event in guide.call_args_list[-3:]]
                self.assertEqual(gates,[(),(c['spokenKo'],),(c['spokenKo'],e.inset.PREDICATE[i])])
                self.assertEqual([e.inset.labels(i,60,a)['reached'] for a in gates],[False,False,True])
            self.assertEqual(read.call_count,2)
        for i,token in ((36,'30바이트'),(37,'120바이트'),(38,'360바이트')):
            arrived = (self.plan['lines'][i-1]['spokenKo'],)
            self.assertNotIn(token,e.inset.labels(i,59,arrived)['caption'])
            self.assertNotIn(token,e.inset.labels(i,60)['caption'])
            self.assertIn(token,e.inset.labels(i,60,arrived)['caption'])

    def test_native_desk_reveal_requires_tick_and_word(self):
        editor = self.editor()
        c = self.job['cues'][60]
        # Cue 4's speech anchor is earlier than the sixth sheet.
        before = self.bank[self.routes[4,59]].trace
        self.assertFalse(any('393,216' in r[3] for r in e.notes(before,4,59,True)))
        native = Mock(mode='RGB',size=(1080,1080))
        native.copy.return_value.resize.return_value = Mock(mode='RGB',size=(984,984))
        with patch.object(e.Native,'read',return_value=native), \
             patch.object(e.ImageDraw,'Draw'), patch.object(e,'notes',return_value=[]) as read:
            for dt in (16,59,60):
                editor._panel(c,c['start']+dt)
            self.assertEqual([event.args[3] for event in read.call_args_list],[False,False,True])

    def test_no_early_outline_in_rounding_comparison(self):
        for i,t,n in ((44,29,0),(44,30,1),(45,29,1),(45,30,2)):
            row = self.bank[self.routes[i,t]].trace
            pose = e.desk.pose(i,t)
            draw = Mock()
            with patch.object(e.Image,'frombytes') as crop:
                e._rounding(Mock(),draw,row,pose)
                self.assertEqual(draw.rectangle.call_count,n)
                self.assertEqual(crop.call_count,2)
                bad = dict(row,readback=['bad']*2)
                self.assertRaisesRegex(ValueError,'texture',e._rounding,Mock(),draw,bad,pose)
                self.assertEqual(crop.call_count,2)

    def test_pair_and_frame_are_separate(self):
        reader = Mock(return_value=Mock(mode='RGB',size=(1080,1080)))
        editor = self.editor(reader)
        with patch.object(e.cut,'label'),patch.object(e.cut,'captioned') as caption:
            pair = editor.pair(16)
            reader.assert_called_with('G1',12772*1001)
            pair.paste.assert_called_with(reader.return_value.resize.return_value,e.PANEL)
            pair.reset_mock()
            editor.frame(0,captioned=False)
            pair.crop.assert_called_with(e.CLEAN)
            pair.paste.assert_any_call('black',e.TILE)
            editor.frame(5)
            caption.assert_called_with(pair)
            reader.return_value.size = (778,778)
            self.assertRaisesRegex(ValueError,'viewport',editor.pair,3)
            for n in (-1,True,.5,self.job['frames']):
                self.assertRaisesRegex(ValueError,'Frame out',editor.pair,n)


if __name__=='__main__':
    unittest.main()
