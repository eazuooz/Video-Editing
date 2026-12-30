"""Synthetic clock fixtures only. Never load recordings, models or images."""
import copy
from io import BytesIO
from itertools import groupby
import json
from pathlib import Path
import unittest
import wave

import clock130 as clock
import guide130
import score130 as score


def encode(doc):
    return json.dumps(doc,ensure_ascii=False).encode()


def fixture(plan):
    takes,raw,items,reports = {},{},[],[]
    for ident,(name,group) in zip(clock.IDS,groupby(plan['lines'],key=lambda r:r['shot']),strict=True):
        lines = list(group)
        text = ' '.join(r['ko'] for r in lines)
        words,ms = [],40
        for line in lines:
            for token in line['ko'].split():
                words.append(dict(text=token,timestamp=[ms/1000,(ms+190)/1000]))
                ms += 220
            ms += 100
        n = 48*ms+2  # Deliberately not frame-aligned.
        pcm = int(ident[1:]).to_bytes(2,'little')*n
        f = BytesIO()
        with wave.open(f,'wb') as wav:
            wav.setparams((1,2,48000,0,'NONE','not compressed'))
            wav.writeframes(pcm)
        takes[ident] = f.getvalue()
        # A synthetic token binds this per-scene JSON to the synthetic manifest.
        token = clock.digest(ident.encode())
        asr = dict(scene=ident,audio_sha256=token,text=text,words=words)
        raw[ident] = encode(asr)
        matches,_ = clock.align(dict(shot=name,text=text,cues=lines),asr,n//2)
        items.append(dict(id=ident,shot=name,samples=n,asrSamples=n//2,file=f'native/{ident}.wav',
                          asrFile=f'asr/chunks/{ident}-scene.wav',asrSha=token,sha256=clock.digest(takes[ident])))
        reports.append(dict(id=ident,shot=name,samples48=n,asrSha=clock.digest(raw[ident]),
                            expected=text,recognized=text,tailOk=True,cues=matches,
                            holds=[],longGaps=[],drops=[],clip=0,relativeDb=0,secondMinusFirst=0))
    joins = [dict(before=a,after=b,naturalGapMs=170,deltaDb=0,holds=[])
             for a,b in zip(clock.IDS,clock.IDS[1:])]
    result = dict(n=130,nativeRate=48000,asrRate=24000,needsReview=[],items=items)
    audit = dict(n=130,plan=clock.PLAN,allBoundaries=True,mapped=list(range(1,61)),
                 items=reports,joins=joins,needsReview=[],joinHolds=[],
                 listened=False,accepted=False,consolidated=False)
    gate = dict(n=130,plan=clock.PLAN,listened=True,acceptedRaw=True,reviewed=list(range(1,61)),
                holds=[],resolutions=[])
    return result,audit,raw,takes,gate


class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (Path(__file__).parent/'plans/130.json').read_bytes()
        cls.plan = json.loads(cls.source)
        cls.inputs = fixture(cls.plan)

    def setUp(self):
        self.result,self.audit,self.raw,self.takes,self.gate = copy.deepcopy(self.inputs)

    def inputs_for_build(self):
        result = encode(self.result)
        self.gate['voice'] = self.audit['voice'] = clock.digest(result)
        review = encode(self.audit)
        self.gate['audit'] = clock.digest(review)
        return self.source,result,review,self.raw,self.takes,self.gate

    def run_clock(self):
        return clock.build(*self.inputs_for_build())

    def test_no_rounding_or_pcm_loss_between_shots(self):
        job,rows,pcm = self.run_clock()
        self.assertEqual(len(job['shots']),21)
        self.assertEqual([c['id'] for c in job['cues']],list(range(1,61)))
        self.assertEqual(job['pcmSha'],clock.digest(pcm))
        self.assertEqual(job['scoreSha'],clock.digest(''.join(
            json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode()))
        json.dumps(job,allow_nan=False)
        self.assertFalse(self.audit['accepted'] or job['videoComplete'] or job['humanApproved'])
        self.assertEqual(job['paddingSamples'],0)
        self.assertTrue(job['localReviewOnly'])
        expected = bytearray()
        visual = 0
        for s,r in zip(job['shots'],self.audit['items'],strict=True):
            off = len(expected)//2
            self.assertEqual(s['start48'],off)
            with wave.open(BytesIO(self.takes[s['id']]),'rb') as f:
                expected.extend(f.readframes(f.getnframes()))
            self.assertEqual(s['end48'],len(expected)//2)
            self.assertEqual(s['start'],visual)
            for i,m in zip(s['cues'],r['cues'],strict=True):
                c = job['cues'][i-1]
                self.assertEqual(c['start'],visual)
                for k in ('start48','end48'):
                    self.assertEqual(c[k],off+m[k])
                self.assertEqual(c['captionStart'],(c['start48']+799)//800)
                self.assertEqual(c['captionEnd'],(c['end48']+799)//800)
                self.assertGreaterEqual(c['captionStart'],visual)
                visual += c['count']
                self.assertLess(c['captionEnd'],visual)
            self.assertEqual(s['start']+s['count'],visual)
        self.assertEqual(expected,pcm)
        self.assertEqual(job['samples48'],len(pcm)//2)
        self.assertEqual(job['frames'],(job['samples48']+799)//800)
        self.assertEqual(job['frames'],job['gameFrames']+job['engineFrames'])
        self.assertLess(visual,sum(clock.frame(r['samples48']) for r in self.audit['items']))

    def test_all_pilot_states_both_guides_and_measured_changes(self):
        job,rows,_ = self.run_clock()
        def key(p):
            return (p['view'],p['clock'],tuple(score.expected(p).items()),
                    guide130.titles(p),guide130.titles(p,'en'))
        expected = {key(score.pose(i,t)) for i in score.VIEWS for t in range(61)}
        self.assertEqual(len(expected),92)
        self.assertEqual(expected,{key(p) for p in rows})
        seen = {}
        for c in job['cues']:
            i = c['id']
            if i not in score.VIEWS:
                continue
            ticks = c['clockFrames']
            self.assertEqual((len(ticks),ticks[0],ticks[-1]),(c['count'],0,60))
            self.assertEqual(ticks,sorted(ticks))
            for j,(t,view) in enumerate(zip(ticks,c['views'],strict=True)):
                idx = seen.setdefault((i,t),len(seen))
                self.assertEqual(view,[c['shot'],j,idx])
                self.assertEqual(rows[idx],score.pose(i,t))
            if i in clock.LAND:
                z = c['changes']
                self.assertEqual(z['text'],clock.LAND[i])
                self.assertEqual(z['frame'],clock.frame(z['start48']))
                self.assertEqual(ticks[z['frame']-c['start']],30)
        self.assertEqual(len(seen),len(rows))

    def test_source_is_a_contiguous_muted_subset_with_inspection(self):
        job,_,_ = self.run_clock()
        games = [s for s in job['shots'] if s['shot'].startswith('G')]
        self.assertEqual([s['window'] for s in games],['door','hall','wall'])
        last = -1
        for s in games:
            slot = self.plan['sourceSlots'][s['shot']]
            cut, = self.plan['gameShots'][s['shot']]['cuts']
            pts = []
            for i in s['cues']:
                c = job['cues'][i-1]
                self.assertEqual(len(c['sourcePts']),c['count'])
                self.assertFalse(c['sourceAudio'])
                pts.extend(c['sourcePts'])
            a,b = s['sourceFirst'],s['sourceStop']
            self.assertLessEqual(a,slot['frameInspection'][0])
            self.assertGreaterEqual(b,slot['frameInspection'][1])
            self.assertEqual(pts,cut['pts'][a-cut['first']:b-cut['first']])
            self.assertEqual(pts[s['anchorFrame']-s['start']],cut['pts'][slot['anchor']-cut['first']])
            self.assertGreater(pts[0],last)
            last = pts[-1]
        self.assertFalse(games[1]['postFlash'])

    def test_short_or_oversize_or_rejected_game_selection(self):
        src = copy.deepcopy(self.plan['gameShots']['G1'])
        slot = self.plan['sourceSlots']['G1']
        cues = [dict(id=1,start=0,captionStart=0),dict(id=2,captionStart=20,captionEnd=70)]
        for n in (35,276):
            with self.assertRaisesRegex(ValueError,'cannot fit'):
                clock.game(dict(shot='G1',count=n,start=0),slot,src,cues)
        src['cuts'][0]['window'] = 'pillar'
        with self.assertRaisesRegex(ValueError,'Wrong source'):
            clock.game(dict(shot='G1',count=90,start=0),slot,src,cues)

    def test_listening_needed_and_pin_must_match(self):
        args = self.inputs_for_build()
        for field,value in [('voice','a'),('audit','b'),('plan','c'),('listened',False),
                            ('reviewed',[1]),('holds',['noise']),('acceptedRaw',False)]:
            with self.subTest(field=field),self.assertRaises(ValueError):
                clock.build(*args[:-1],dict(self.gate,**{field:value}))

    def test_unresolved_review_and_join_block(self):
        self.audit['items'][0].update(holds=['tail','channelReadback'],tailOk=False)
        self.audit['joins'][0].update(holds=['joinGap'],naturalGapMs=720)
        self.result['needsReview'] = self.audit['needsReview'] = ['s01']
        self.audit['joinHolds'] = ['s02']
        with self.assertRaisesRegex(ValueError,'Missing listening'):
            self.run_clock()
        self.gate['resolutions'] = [dict(shot='s01',flag=f,verified=True,evidence='Fixture only')
                                    for f in ('tail','channelReadback')]
        with self.assertRaisesRegex(ValueError,'Missing listening'):
            self.run_clock()
        self.gate['resolutions'].append(dict(after='s02',flag='joinGap',verified=False,evidence=''))
        with self.assertRaisesRegex(ValueError,'incomplete listening'):
            self.run_clock()
        self.gate['resolutions'][-1].update(verified=True,evidence='Fixture only')
        self.run_clock()
        self.assertEqual(self.audit['joinHolds'],['s02'])

    def test_even_verified_note_never_clears_hard_hold(self):
        for key,change in [('items',dict(clip=1)),('items',dict(secondMinusFirst=-5.1)),
                           ('items',dict(drops=[{}])),('items',dict(relativeDb=5.01)),
                           ('items',dict(holds=['noise'])),('joins',dict(deltaDb=-3)),
                           ('joins',dict(naturalGapMs=-1))]:
            with self.subTest(change=change),self.assertRaises(ValueError):
                self.audit = copy.deepcopy(self.inputs[1])
                self.audit[key][0].update(change)
                selector = dict(shot='s01') if key=='items' else dict(after='s02')
                self.gate['resolutions'] = [dict(**selector,flag=next(iter(change)),verified=True,
                                                  evidence='Fixture only')]
                self.run_clock()

    def test_hard_block_silence_and_clipping_even_with_updated_hash(self):
        for value in (0,-32768,32767):
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'clipping or silence'):
                item = self.result['items'][0]
                self.takes['s01'] = self.takes['s01'][:44]+value.to_bytes(2,'little',signed=True)*item['samples']
                item['sha256'] = clock.digest(self.takes['s01'])
                self.run_clock()

    def test_blind_evidence_cannot_sign_itself_off(self):
        for key in ('listened','accepted','consolidated'):
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'intact blind audit'):
                self.audit = copy.deepcopy(self.inputs[1])
                self.audit[key] = True
                self.run_clock()

    def test_long_word_gap_requires_exact_evidence_then_listening(self):
        raw = json.loads(self.raw['s01'])
        words = raw['words']
        # Keep all four outside cue boundaries, extend one gap to 680 ms.
        t = words[-6]['timestamp'][1]
        words[-5]['timestamp'] = [t,t+0.05]
        words[-4]['timestamp'] = [t+0.05,t+0.10]
        words[-3]['timestamp'] = [t+0.10,t+0.15]
        words[-2]['timestamp'] = [t+0.830,words[-1]['timestamp'][0]]
        for w in words:
            w['timestamp'] = [round(t,3) for t in w['timestamp']]
        self.raw['s01'] = encode(raw)
        report = self.audit['items'][0]
        report['asrSha'] = clock.digest(self.raw['s01'])
        with self.assertRaisesRegex(ValueError,'Wrong gap'):
            self.run_clock()
        report.update(holds=['longWordGap'],longGaps=[dict(afterWord=len(words)-3,gap48=32640)])
        self.audit['needsReview'] = ['s01']
        with self.assertRaisesRegex(ValueError,'Missing listening'):
            self.run_clock()
        self.gate['resolutions'] = [dict(shot='s01',flag='longWordGap',verified=True,evidence='Fixture only')]
        self.run_clock()

    def test_cannot_invent_named_action_time_inside_merged_word(self):
        row = next(r for r in self.audit['items'] if r['shot']=='D6')
        raw = json.loads(self.raw[row['id']])
        words = raw['words']
        j = row['cues'][0]['afterWord']-1
        words[j-1:j+1] = [dict(text=words[j-1]['text']+words[j]['text'],
                               timestamp=[words[j-1]['timestamp'][0],words[j]['timestamp'][1]])]
        self.raw[row['id']] = encode(raw)
        row['asrSha'] = clock.digest(self.raw[row['id']])
        for cue in row['cues']:
            if cue['firstWord']>j:
                cue['firstWord'] -= 1
            cue['afterWord'] -= 1
        with self.assertRaisesRegex(ValueError,'word edge for cue 18'):
            self.run_clock()

    def test_external_changes_and_word_overlaps(self):
        args = self.inputs_for_build()
        with self.assertRaises(ValueError):
            clock.build(self.source+b' ',*args[1:])
        with self.assertRaisesRegex(ValueError,'WAV hash'):
            clock.build(*args[:4],dict(self.takes,s01=self.takes['s02']),self.gate)
        with self.assertRaisesRegex(ValueError,'Changed ASR'):
            clock.build(*args[:3],dict(self.raw,s01=self.raw['s02']),*args[4:])
        raw = json.loads(self.raw['s01'])
        words = raw['words']
        j = self.audit['items'][0]['cues'][0]['afterWord']
        words[j-1:j+1] = [dict(text=words[j-1]['text']+words[j]['text'],
                                timestamp=[words[j-1]['timestamp'][0],words[j]['timestamp'][1]])]
        self.raw['s01'] = encode(raw)
        self.audit['items'][0]['asrSha'] = clock.digest(self.raw['s01'])
        with self.assertRaisesRegex(ValueError,'whole words'):
            self.run_clock()


if __name__=='__main__':
    unittest.main()
