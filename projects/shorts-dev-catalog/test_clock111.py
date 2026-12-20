import copy
import unittest
import clock111 as c
from flight111 import game, PLAN, ROOT, P, read, sha


class CheckClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=c.packets()
        cls.cues=cls.job['cues']
        cls.plan=read(P/'plans/111.json')

    def test_intact(self):
        self.assertEqual(sha(P/'plans/111.json'),PLAN)
        self.assertEqual(self.job['frames'],5420)
        end=0
        for i,cue in enumerate(self.cues,1):
            self.assertEqual((i,cue['start']),(cue['id'],end))
            self.assertEqual(cue['count']*400,cue['samples']+cue['silence'])
            self.assertLessEqual(cue['lead']*400,cue['silence'])
            self.assertLessEqual(cue['edges']['release'],cue['count'])
            end+=cue['count']
        self.assertEqual(end,self.job['frames'])
        self.assertEqual(sum(r['samples'] for r in self.cues),2096640)

    def test_same_grip_switch(self):
        for i,frame in [(6,588),(13,1471),(29,3412)]:
            cue=self.cues[i-1]
            change=cue['changes']
            cut=frame-cue['start']
            self.assertEqual(change['frame'],cut)
            self.assertEqual(cue['clockFrames'],[0]*cut+[1]*(cue['count']-cut))

    def test_turns(self):
        for i,turn in [(2,58),(41,42)]:
            cue=self.cues[i-1]
            self.assertEqual(cue['clockFrames'].index(30),turn)
            self.assertEqual(set(cue['clockFrames']),set(range(61)))

    def test_span(self):
        self.assertEqual(self.job['wrist']['span'],[4488,4672])
        self.assertAlmostEqual(self.job['wrist']['gapCm'],5.687,places=3)
        self.assertEqual(len({r[2] for r in self.cues[37]['views']}),1)
        self.assertEqual(self.cues[36]['clockFrames'].index(60),90)
        self.assertEqual({r[2] for cue in self.cues for r in cue.get('views',[])},set(range(944)))

    def test_wrong_stop(self):
        plan=copy.deepcopy(self.plan)
        plan['gameShots']['G2']['cuts'][0]['stop']+=1
        with self.assertRaises(ValueError):
            game(plan)

    def test_mistimed(self):
        for words in ([],[(0,'줄이면',3,7)]*2,[(0,'줄이면',4,23)]):
            with self.assertRaises(ValueError):
                c.motion(6,25,dict(start=0,release=20),words)

    def test_no_replay(self):
        pts=[v for cue in self.cues for v in cue.get('sourcePts',[])]
        self.assertEqual(len(pts),206)
        self.assertEqual(len(set(pts)),103)
        self.assertEqual(pts,sorted(pts))
        self.assertEqual(pts[::2],pts[1::2])

    def test_clock_skip(self):
        with self.assertRaises(ValueError):
            c.motion(41,80,dict(start=0,release=70),[(0,'펴도',24,52)])
