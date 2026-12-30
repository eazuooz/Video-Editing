"""CPU only. Synthetic PCM and word spans, real locked text and pilot metadata."""
from copy import deepcopy
from itertools import groupby
from struct import pack
import unittest
from unittest.mock import patch

import clock120 as clock
from readback130 import align


def simulated(plan,lead=0):
    files,edits,items,rows = {},{},[],[]
    for n,(shot,cues) in enumerate(groupby(plan['lines'],key=lambda c:c['shot']),1):
        k = f's{n:02}'
        block = list(cues)
        text = ' '.join(c['ko'] for c in block)
        words = []
        for j,word in enumerate(text.replace('일곱 조각을','일곱조각을').split()):
            a = 10+22*j+(lead if shot=='G1' else 0)
            words.append(dict(text=word,timestamp=[a/100,(a+17)/100]))
        samples = 480*(a+27)+2*n
        pcm = pack('<h',n)*samples
        files[k] = pack('<4sI4s4sIHHIIHH4sI',b'RIFF',len(pcm)+36,b'WAVE',b'fmt ',16,1,1,
                        48000,96000,2,16,b'data',len(pcm))+pcm
        pin = clock.digest(files[k])
        items.append(dict(id=k,shot=shot,samples=samples,sha256=pin,file=f'native/{k}.wav',
                          asrSamples=samples//2,asrSha=pin,asrFile=f'asr/chunks/{k}-scene.wav'))
        raw = dict(scene=k,audio_sha256=pin,text=text,words=words)
        edits[k] = clock.encode(raw)
        mapped,_ = align(dict(shot=shot,text=text,cues=block),raw,samples//2)
        rows.append(dict(id=k,shot=shot,expected=text,recognized=text,asrSha=clock.digest(edits[k]),
                         samples48=samples,cues=mapped,longGaps=[],clip=0,secondMinusFirst=0,
                         activeMedianDb=-19,firstActiveMs=100,lastActiveMs=(a+17)*10,tailOk=True,
                         drops=[],holds=['channelReadback'] if n==3 else []))
    voice = dict(n=120,items=items,origins=dict.fromkeys(clock.IDS,clock.ORIGINAL))
    report = dict(n=120,plan=clock.PLAN,items=rows,joins=clock.compare(rows),
                  mapped=clock.LINES,listen='f'*64)
    gate = dict(n=120,plan=clock.PLAN,audit=clock.digest(clock.encode(report)),
                voice=clock.digest(clock.encode(voice)),listen=report['listen'],reviewed=clock.LINES,
                acceptedRaw=True,listened=True,humanApproved=False,holds=[],
                resolutions=[dict(shot='s03',flag='channelReadback',verified=True,evidence='mock')])
    return voice,report,edits,files,gate


def fake_record(selection):
    return patch.object(clock,'_record',return_value=(dict(items=selection[0]['items'],needsReview=['s03']),{},{}))


class TokenClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock.takes_plan()
        cls.selection = simulated(cls.plan)
        with fake_record(cls.selection):
            cls.job,cls.rows,cls.raw = clock.build(cls.selection)

    def test_whole_shots_and_exact_duration(self):
        job = self.job
        self.assertEqual(self.rows,self.selection[:3])
        self.assertEqual(self.raw,b''.join(x[44:] for x in self.selection[3].values()))
        self.assertEqual(job['samples48']*2,len(self.raw))
        self.assertEqual(job['frames'],clock.frame(job['samples48']))
        self.assertNotEqual(job['frames']*800,job['samples48'])
        self.assertEqual((job['paddingSamples'],len(job['shots']),len(job['cues'])),(0,19,68))
        self.assertLess(job['cues'][-1]['captionEnd'],job['frames'])
        for c in job['cues']:
            self.assertEqual(c['captionStart'],clock.frame(c['start48']))
            self.assertEqual(c['captionEnd'],clock.frame(c['end48']))
            self.assertEqual(c['anchorFrame'],clock.frame(c['changes']['start48']))
            self.assertEqual(c['changes']['phrase'],c['spokenKo'])

    def test_game_uses_ms_not_fixed_step(self):
        g = clock.game
        rows = g.index(self.job,self.plan,g._records(self.plan))
        self.assertEqual(len(rows),self.job['gameFrames'])
        self.assertEqual(len(rows)+self.job['engineFrames'],self.job['frames'])
        for name,i,pts,src in [('G1',2,159684,9581),('G2',27,442333,26540)]:
            row = rows[name,pts]
            c = self.job['cues'][i-1]
            self.assertEqual((row['frame'],row['sourceFrame']),(c['anchorFrame'],src))
            self.assertFalse(c['sourceAudio'])
            seq = [p for (s,p) in rows if s==name]
            self.assertEqual({b-a for a,b in zip(seq,seq[1:])},{16,17})
        self.assertEqual(self.job['cues'][25]['changes']['words'],['일곱조각을'])
        long = simulated(self.plan,lead=100)
        with fake_record(long):
            self.assertRaisesRegex(ValueError,'G1 exceeds',clock.build,long)

    def test_all_unity_positions_and_delayed_answers(self):
        unity = [c for c in self.job['cues'] if c['id'] in clock.PHRASES]
        self.assertEqual(len(unity),63)
        self.assertEqual(sum(len(c['events']) for c in unity),68)
        for c in unity:
            i = c['id']
            self.assertEqual(len(c['clockFrames']),c['count'])
            for event in c['events']:
                self.assertEqual(clock.motion.resolve(c,event['frame'])[:2],(i,event['tick']))
            if i in (40,62,63):
                previous = c if c['anchorFrame']>c['start'] else self.job['cues'][i-2]
                self.assertEqual(clock.motion.resolve(previous,c['anchorFrame']-1)[:2],(i-1,29 if i==40 else 60))
        for i,values in [(54,[12,24]),(68,[60,60])]:
            c = self.job['cues'][i-1]
            self.assertEqual([m['tick'] for m in c['events']],values)
            a,b = [m['frame'] for m in c['events']]
            self.assertLess(a,b)
            label = lambda f:' '.join(clock.motion.resolve(c,f)[2])
            self.assertIn('28%' if i==54 else '12',label(a))
            self.assertNotIn('10%' if i==54 else '13',label(b-1))
            self.assertIn('10%' if i==54 else '13',label(b))
        job = deepcopy(self.job)
        c = job['cues'][53]
        c['clockFrames'][c['events'][1]['frame']-c['start']-1] = 24
        self.assertRaisesRegex(ValueError,'Unity timing',clock._coverage,job,self.plan)

    def test_record_identity_and_independent_subset(self):
        # The original metadata is immutable. The candidate branch is mocked.
        original = clock._record(clock.BASE,clock.ORIGINAL,clock.IDS)
        result,doc,book = original
        rows = [dict(id=k,holds=['channelReadback'] if k in result['needsReview'] else []) for k in clock.IDS]
        voice = dict(items=deepcopy(result['items']),origins=dict.fromkeys(clock.IDS,clock.ORIGINAL))
        clock._origins(voice,rows)
        selected = ['s03','s16']
        changed = deepcopy(voice)
        changed['origins']['s06'] = 'd'*64
        self.assertRaisesRegex(ValueError,'Unexpected replacement',clock._origins,changed,rows)
        candidates = [dict(r,sha256='d'*64,asrSha='e'*64) for r in result['items'] if r['id'] in clock.PICKUPS]
        req = dict(doc,scenes=[s for s in doc['scenes'] if s['id'] in clock.PICKUPS],
                   predecessor=clock.ORIGINAL,startAfter=dict.fromkeys(clock.PICKUPS,1),
                   study=clock.SOURCES['trials/120-raw-listen-v1.json'],driver=clock.SOURCES['pickup120.py'])
        latest = {k:dict(book[k],seed=2) for k in clock.PICKUPS}
        new = dict(items=candidates,needsReview=[])
        for item in candidates:
            k = item['id']
            if k in selected:
                j = clock.IDS.index(k)
                voice['items'][j] = dict(item)
                voice['origins'][k] = 'c'*64
                rows[j]['holds'] = []
        def origins():
            with patch.object(clock,'_record',side_effect=[original,(new,req,latest)]) as rd:
                clock._origins(voice,rows)
                rd.assert_called_with(clock.BASE.parent/'pickup-5168034870c86997','c'*64,clock.PICKUPS)
        origins()
        latest['s16']['seed'] = 1
        self.assertRaisesRegex(ValueError,'Repeated',origins)
        latest['s16']['seed'] = 2
        voice['items'][15]['sha256'] = 'f'*64
        self.assertRaisesRegex(ValueError,'Unverified shot',origins)
        voice['origins']['s16'] = 'b'*64
        self.assertRaisesRegex(ValueError,'Unexpected replacement',origins)

    def test_unaccepted_voice_or_edited_bytes(self):
        voice,report,edits,files,gate = self.selection
        with fake_record(self.selection):
            for change in (dict(listened=False),dict(acceptedRaw=False),dict(reviewed=[]),dict(holds=['gap']),
                           dict(voice='changed'),dict(audit='changed'),dict(resolutions=[]),
                           dict(resolutions=gate['resolutions']*2),dict(humanApproved=True)):
                self.assertRaises(ValueError,clock._checked,voice,report,dict(gate,**change))
            old = dict(report,listen=clock.SOURCES['trials/120-raw-listen-v1.json'])
            stale = dict(gate,listen=old['listen'],audit=clock.digest(clock.encode(old)))
            self.assertRaises(ValueError,clock._checked,voice,old,stale)
            self.assertRaisesRegex(ValueError,'Changed ASR',clock.build,
                                   (voice,report,dict(edits,s01=edits['s01']+b' '),files,gate))
            self.assertRaisesRegex(ValueError,'Native WAV hash',clock.build,
                                   (voice,report,edits,dict(files,s01=files['s01'][:-2]),gate))

    def test_levels_holds_and_joins_cannot_be_cleared_by_rehashing(self):
        voice,report,_,_,gate = self.selection
        with fake_record(self.selection):
            for key,changes in [('items',[{'clip':1},{'secondMinusFirst':-6},{'relativeDb':1},
                                         {'drops':[1]},{'drops':None},{'tailOk':False},{'activeMedianDb':-27}]),
                                ('joins',[{'deltaDb':1},{'naturalGapMs':205},{'after':'s06'},
                                          {'holds':['joinGap']}])]:
                for change in changes:
                    bad = deepcopy(report)
                    bad[key][0].update(change)
                    updated = dict(gate,audit=clock.digest(clock.encode(bad)))
                    self.assertRaises(ValueError,clock._checked,voice,bad,updated)


if __name__=='__main__':
    unittest.main()
