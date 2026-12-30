"""Exercise the real #118 script and receipts with mock byte buffers and artificial word times."""
from copy import deepcopy
from itertools import groupby
import unittest
from unittest.mock import patch

import clock118 as clock
import game118
from readback130 import align


def simulated(plan):
    """In-memory function inputs only. Never use for an actual edit."""
    edits,files,items,rows,joins = {},{},[],[],[]
    for number,(shot,lines) in enumerate(groupby(plan['lines'],lambda c:c['shot']),1):
        k = f's{number:02}'
        block = list(lines)
        text = ' '.join(c['ko'] for c in block)
        words = []
        for j,cue in enumerate(block):
            for h,token in enumerate(cue['ko'].split()):
                start = 10+170*j+20*h
                words.append(dict(text=token,timestamp=[start/100,(start+18)/100]))
        samples = 48000*(170*len(block)+10)//100+2*number  # Deliberately not frame-aligned.
        files[k] = bytes([number])*(2*samples)
        pin = clock.digest(files[k])
        item = dict(id=k,shot=shot,samples=samples,sha256=pin,file=f'native/{k}.wav',
                    asrSamples=samples//2,asrSha=pin)
        raw = dict(scene=k,audio_sha256=pin,text=text,words=words)
        edits[k] = clock.encode(raw)
        mapped,seq = align(dict(text=text,cues=block,shot=shot),raw,samples//2)
        gaps = [dict(afterWord=h,gap48=2*(b[1]-a[2])) for h,(a,b) in enumerate(zip(seq,seq[1:]))
                if 2*(b[1]-a[2])>31200]
        rows.append(dict(id=k,shot=shot,expected=text,recognized=text,asrSha=clock.digest(edits[k]),
                         samples48=samples,cues=mapped,longGaps=gaps,clip=0,secondMinusFirst=0,
                         relativeDb=0,drops=[],holds=['longWordGap'] if gaps else []))
        if items:
            joins.append(dict(before=items[-1]['id'],after=k,deltaDb=0,naturalGapMs=175,holds=[]))
        items.append(item)
    ids = list(range(1,68))
    voice = dict(n=118,items=items)
    report = dict(n=118,plan=clock.PLAN,items=rows,joins=joins,mapped=ids,listen='f'*64)
    gate = dict(n=118,plan=clock.PLAN,audit=clock.digest(clock.encode(report)),
                voice=clock.digest(clock.encode(voice)),listen=report['listen'],reviewed=ids,
                holds=[],listened=True,acceptedRaw=True,
                resolutions=[dict(shot=row['id'],flag='longWordGap',verified=True,evidence='mock')
                             for row in rows if row['holds']])
    return voice,report,edits,files,gate


class DeskClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock.takes_plan()
        cls.selection = simulated(cls.plan)
        with patch.object(clock,'native',side_effect=lambda data,item:data) as verify:
            cls.job,_,cls.raw = clock.build(cls.selection)
            assert verify.call_count==18

    def test_no_padding_and_measured_caption_bounds(self):
        j = self.job
        files = self.selection[3]
        self.assertEqual(self.raw,b''.join(files.values()))
        self.assertEqual(j['samples48']*2,len(self.raw))
        self.assertEqual(j['frames'],clock.frame(j['samples48']))
        self.assertNotEqual(j['frames']*800,j['samples48'])
        self.assertEqual((j['paddingSamples'],len(j['shots']),len(j['cues'])),(0,18,67))
        for c in j['cues']:
            self.assertEqual(c['captionStart'],clock.frame(c['start48']))
            self.assertEqual(c['captionEnd'],clock.frame(c['end48']))
            self.assertEqual(c['anchorFrame'],clock.frame(c['changes']['start48']))
            self.assertEqual(c['changes']['phrase'],c['spokenKo'])
        self.assertEqual(clock.view._validate(j),self.plan)

    def test_actual_game_metadata_no_reader(self):
        rows = game118.index(self.job,self.plan,game118._records(self.plan))
        self.assertEqual(len(rows),self.job['gameFrames'])
        self.assertIn(('G1',12801*1001),rows)
        for shot,(ident,n,x) in clock.TARGETS.items():
            row = rows[shot,n*1001]
            self.assertEqual(row['frame'],self.job['cues'][ident-1]['anchorFrame'])
            self.assertEqual(row['viewport'],(x,232,x+778,1010))
            track = [p for s,p in rows if s==shot]
            self.assertEqual(track,list(range(track[0],track[-1]+1001,1001)))

    def test_edited_source_and_missing_button_ring(self):
        source = self.plan['gameShots']['G1']
        cues = self.job['cues'][:2]
        for bad in ({'timeBase':[1,15360]},{'pts':source['cuts'][0]['pts'][:-1]},
                    {'viewport':[0,0,1080,1080]}, {'window':'G1'}):
            record = dict(source,cuts=[dict(source['cuts'][0],**bad)])
            self.assertRaises(ValueError,clock.attach_game,deepcopy(cues),record)
        for key,change in (('anchorFrame',50),('count',400)):
            group = deepcopy(cues)
            group[0][key] = change
            self.assertRaises(ValueError,clock.attach_game,group,source)
        group = [dict(c,start=10*i,count=10,anchorFrame=10*i) for i,c in enumerate(cues)]
        self.assertRaisesRegex(ValueError,'closed button',clock.attach_game,group,source)

    def test_noun_and_predicate_need_separate_readings(self):
        for i in (32,35):
            c = self.job['cues'][i-1]
            self.assertGreater(c['resultFrame'],c['anchorFrame'])
            self.assertEqual(c['resultChange']['phrase'],clock.view.inset.PREDICATE[i])
            joined = c['spokenKo']+c['resultChange']['phrase']
            changed = dict(c,firstWord=0,afterWord=1,start48=0,end48=9600)
            self.assertRaisesRegex(ValueError,'Separate',clock.mark,changed,[(joined,100,2000)],0)

    def test_exact_first_and_last_sample_clock(self):
        for i in clock.SAMPLES:
            c = self.job['cues'][i-1]
            ticks = c['clockFrames']
            end = ticks.index(60)
            self.assertEqual(ticks[end-60:end+1],list(range(61)))
            self.assertGreaterEqual(c['start']+end,c['anchorFrame'])
            self.assertRaisesRegex(ValueError,'one-second',clock.ticks,dict(c,start=0,count=60,
                                   anchorFrame=10,captionStart=0,captionEnd=58))

    def test_each_ink_change_at_its_word(self):
        for i in (19,26,44,45,49,50):
            c = self.job['cues'][i-1]
            self.assertEqual(c['start']+c['clockFrames'].index(30),c['anchorFrame'])
        for i in (53,55,56,61,64,65):
            c = self.job['cues'][i-1]
            self.assertEqual(c['start']+c['clockFrames'].index(60),c['anchorFrame'])
        final = self.job['cues'][64]['clockFrames']
        self.assertEqual(final[final.index(45):final.index(60)+1],list(range(45,61)))
        fourth = self.job['cues'][3]
        self.assertEqual(fourth['start']+fourth['clockFrames'].index(20),
                         clock.frame(fourth['changes']['end48'])-1)
        self.assertGreater(fourth['count']-fourth['clockFrames'].index(60),1)
        for i in (44,61,65):
            c = self.job['cues'][i-1]
            self.assertRaises(ValueError,clock.ticks,dict(c,anchorFrame=c['captionStart']))

    def test_gate_or_bytes_cannot_be_replaced(self):
        voice,report,edits,files,gate = self.selection
        with patch.object(clock,'native',side_effect=AssertionError('Premature voice access')):
            for bad in (dict(acceptedRaw=False),dict(listened=False),dict(holds=['gap']),
                        dict(reviewed=[1]),dict(plan='old'),dict(audit='old'),dict(listen='old'),
                        dict(voice='old'),dict(resolutions=[])):
                self.assertRaises(ValueError,clock.build,(voice,report,edits,files,dict(gate,**bad)))
        damaged = dict(edits,s01=edits['s01']+b' ')
        with patch.object(clock,'native',side_effect=lambda data,item:data):
            self.assertRaisesRegex(ValueError,'Changed ASR',clock.build,(voice,report,damaged,files,gate))

    def test_unresolved_levels_and_joins(self):
        voice,report,_,_,gate = self.selection
        for change in ({'clip':1},{'secondMinusFirst':-6},{'relativeDb':5.1},{'drops':[1]}):
            bad = deepcopy(report)
            bad['items'][1].update(change)
            updated = dict(gate,audit=clock.digest(clock.encode(bad)))
            self.assertRaisesRegex(ValueError,'levels',clock._checked,voice,bad,updated)
        for change in ({'deltaDb':3},{'naturalGapMs':651},{'after':'s05'},{'holds':['joinGap']}):
            bad = deepcopy(report)
            bad['joins'][0].update(change)
            updated = dict(gate,audit=clock.digest(clock.encode(bad)))
            self.assertRaisesRegex(ValueError,'join',clock._checked,voice,bad,updated)


if __name__=='__main__':
    unittest.main()
