"""CPU-only #119 edit tests. Synthetic times and buffers, no actual voice or media."""
from copy import deepcopy
from itertools import groupby
import unittest
from unittest.mock import patch

import clock119 as clock
from readback130 import align


def simulated(plan, *, last_lead_cs=0):
    files,edits,items,rows = {},{},[],[]
    for n,(shot,cues) in enumerate(groupby(plan['lines'],key=lambda c:c['shot']),1):
        k = f's{n:02}'
        block = list(cues)
        text = ' '.join(c['ko'] for c in block)
        words = []
        for j,word in enumerate(text.split()):
            a = 10+22*j+(last_lead_cs if shot=='G3' else 0)
            words.append(dict(text=word,timestamp=[a/100,(a+17)/100]))
        samples = 480*(a+27)+2*n  # Keep partial frames at every take edge.
        files[k] = bytes([n])*(2*samples)
        pin = clock.digest(files[k])
        items.append(dict(id=k,shot=shot,samples=samples,sha256=pin,file=f'native/{k}.wav',
                          asrSamples=samples//2,asrSha=pin))
        raw = dict(scene=k,audio_sha256=pin,text=text,words=words)
        edits[k] = clock.encode(raw)
        mapped,_ = align(dict(shot=shot,text=text,cues=block),raw,samples//2)
        rows.append(dict(id=k,shot=shot,expected=text,recognized=text,asrSha=clock.digest(edits[k]),
                         samples48=samples,cues=mapped,longGaps=[],clip=0,secondMinusFirst=0,
                         activeMedianDb=-19,firstActiveMs=100,lastActiveMs=(a+17)*10,tailOk=True,
                         drops=[],holds=['channelReadback'] if n==1 else []))
    voice = dict(n=119,items=items)
    report = dict(n=119,plan=clock.PLAN,items=rows,joins=clock.compare(rows),
                  mapped=list(range(1,68)),listen='f'*64)
    gate = dict(n=119,plan=clock.PLAN,audit=clock.digest(clock.encode(report)),
                voice=clock.digest(clock.encode(voice)),listen=report['listen'],reviewed=report['mapped'],
                acceptedRaw=True,listened=True,humanApproved=False,holds=[],
                resolutions=[dict(shot='s01',flag='channelReadback',verified=True,evidence='mock')])
    return voice,report,edits,files,gate


class SoldierClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock.takes_plan()
        cls.selection = simulated(cls.plan)
        with patch.object(clock,'native',side_effect=lambda data,item:data) as check:
            cls.job,cls.rows,cls.raw = clock.build(cls.selection)
            assert check.call_count==18

    def test_exact_native_duration_and_whole_words(self):
        job = self.job
        self.assertEqual(self.rows,self.selection[:3])
        self.assertEqual(self.raw,b''.join(self.selection[3].values()))
        self.assertEqual(job['samples48']*2,len(self.raw))
        self.assertEqual(job['frames'],clock.frame(job['samples48']))
        self.assertNotEqual(job['frames']*800,job['samples48'])
        self.assertEqual((job['paddingSamples'],len(job['shots']),len(job['cues'])),(0,18,67))
        self.assertLess(job['cues'][-1]['captionEnd'],job['frames'])
        for c in job['cues']:
            self.assertEqual(c['captionStart'],clock.frame(c['start48']))
            self.assertEqual(c['captionEnd'],clock.frame(c['end48']))
            self.assertEqual(c['anchorFrame'],clock.frame(c['changes']['start48']))
            self.assertLessEqual(c['firstWord'],c['changes']['firstWord'])
            self.assertLessEqual(c['changes']['afterWord'],c['afterWord'])
            self.assertEqual(c['changes']['phrase'],(clock.PHRASES|clock.GAME_PHRASES)[c['id']])

    def test_exact_three_observed_game_frames_and_silent_native_tracks(self):
        g = clock.game
        rows = g.index(self.job,self.plan,g._records(self.plan))
        self.assertEqual(len(rows),self.job['gameFrames'])
        self.assertEqual(len(rows)+self.job['engineFrames'],self.job['frames'])
        for shot,ident,number in [('G1',2,18197),('G2',43,8650),('G3',67,19012)]:
            row = rows[shot,number*1001]
            cue = self.job['cues'][ident-1]
            self.assertEqual(row['frame'],cue['anchorFrame'])
            self.assertIs(cue['sourceAudio'],False)
            track = [p for s,p in rows if s==shot]
            self.assertEqual(track,list(range(track[0],track[-1]+1001,1001)))
            if shot=='G3':
                self.assertTrue(row['pointerForbidden'])
                self.assertTrue(18968*1001<=track[0]<track[-1]<19122*1001)

    def test_long_last_question_must_hold_not_shift_anchor(self):
        with patch.object(clock,'native',side_effect=lambda data,item:data):
            self.assertRaisesRegex(ValueError,'G3 starts before',clock.build,
                                   simulated(self.plan,last_lead_cs=28))

    def test_word_edges_control_landings(self):
        starts = dict(levelBalls=32,stairs=34,carry=5)
        for i,first,second,at_end in [(9,5,6,True),(34,32,33,False),(37,40,41,True),
                                     (39,34,35,False),(40,35,36,False),(41,47,48,False),
                                     (41,54,55,True)]:
            c = self.job['cues'][i-1]
            edge = clock.frame(c['changes']['end48']) if at_end else c['anchorFrame']
            k = edge-c['start']
            poses = c['clockFrames'][k-1:k+1]
            self.assertEqual([clock.game.binding.prep.scheduled(i,t,starts)[1] for t in poses],
                             [first,second],i)

    def test_box_first_impulse_precedes_later_response(self):
        c = self.job['cues'][51]
        a,b = c['anchorFrame']-c['start'],clock.frame(c['changes']['end48'])-c['start']
        self.assertEqual(set(c['clockFrames'][a:b]),{2})
        self.assertTrue(set(c['clockFrames'][b:]).intersection(range(30,39)))
        for i in (62,65):
            c = self.job['cues'][i-1]
            self.assertEqual(c['start']+c['clockFrames'].index(60),c['anchorFrame'])

    def test_missing_visibility_is_a_hold(self):
        job = deepcopy(self.job)
        cue = job['cues'][33]
        cue['clockFrames'] = [min(59,t) for t in cue['clockFrames']]
        self.assertRaisesRegex(ValueError,'Missing measured state 34/33',clock._coverage,job,self.plan)

    def test_exact_listening_and_bytes_required(self):
        voice,report,edits,files,gate = self.selection
        with patch.object(clock,'native',side_effect=AssertionError('Premature audio access')):
            for bad in (dict(listened=False),dict(acceptedRaw=False),dict(plan='old'),dict(reviewed=[]),
                        dict(voice='old'),dict(audit='changed'),dict(holds=['gap']),dict(listen='other'),
                        dict(resolutions=[]),dict(resolutions=gate['resolutions']*2)):
                self.assertRaises(ValueError,clock.build,(voice,report,edits,files,dict(gate,**bad)))
            changed = dict(edits,s01=edits['s01']+b' ')
            self.assertRaisesRegex(ValueError,'Changed ASR',clock.build,(voice,report,changed,files,gate))

    def test_rehashed_level_or_join_changes_rechecked(self):
        voice,report,_,_,gate = self.selection
        for key,changes in [('items',[{'clip':1},{'secondMinusFirst':-6},{'relativeDb':1},
                                     {'drops':[1]},{'tailOk':False},{'activeMedianDb':-27}]),
                            ('joins',[{'deltaDb':1},{'naturalGapMs':205},{'after':'s06'},
                                      {'holds':['joinGap']}])]:
            for change in changes:
                bad = deepcopy(report)
                bad[key][0].update(change)
                updated = dict(gate,audit=clock.digest(clock.encode(bad)))
                self.assertRaises(ValueError,clock._checked,voice,bad,updated)


if __name__=='__main__':
    unittest.main()
