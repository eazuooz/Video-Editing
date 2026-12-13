"""037 playback contracts, including wrong sound and invalid source clocks."""
import copy
import unittest
import numpy as np
from series import P, Q, read, sha
import cue037
import music037
import score037
from grid037 import panel


class Beat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read(P/'plans/037.json')
        proof = read(P/'trials/037-sound-comparison.json')
        w = Q/'037'/proof['windows']
        assert sha(w) == proof['windowSha']
        cls.src = read(w)

    def test_clean_windows(self):
        for k, item in self.plan['gameShots'].items():
            n = len(item['cuts'][0]['pts'])-cue037.tail.get(k,0)
            times = cue037.timeline_clips(k,item,self.src,n)
            self.assertEqual(times,item['cuts'][0]['pts'][:n])
            for j in ('019','023'):
                for shot in read(P/f'plans/{j}.json')['gameShots'].values():
                    self.assertTrue(times[-1]/1000 < shot['start'] or times[0]/1000 >= shot['end'])
            with self.assertRaises(AssertionError):
                cue037.timeline_clips(k,item,self.src,n+1)
            broken = copy.deepcopy(item)
            broken['cuts'][0]['pts'][2] = times[1]
            with self.assertRaises(AssertionError):
                cue037.timeline_clips(k,broken,self.src,3)

    def test_same_race_different_decisions(self):
        cuts = music037.examples()
        music037.verify(cuts)
        self.assertTrue(np.array_equal(cuts['nextBar'][:48000],cuts['immediate'][:48000]))
        self.assertFalse(np.array_equal(cuts['nextBar'][48000:96000],cuts['immediate'][48000:96000]))
        cuts['linked'][97000] = np.nan
        with self.assertRaises(AssertionError):
            music037.verify(cuts)

    def test_timing_across_arbitrary_dialogue_lengths(self):
        score037.check_clock()
        for i,kind in score037.slots.items():
            length=cue037.tracks[kind]['frames']
            for start in (92,144,185):
                def frame(v):
                    return cue037.pose(i,start+v,start+length+9,dict(example=start))
                self.assertEqual(frame(-1)['tick'],-1)
                self.assertEqual(frame(0)['tick'],0)
                self.assertEqual(frame(length+1)['tick'],length-1)
                if i==7:
                    self.assertEqual([frame(v)['layers'] for v in (119,120,239,240)],[1,2,2,3])
                else:
                    hit=180 if i==29 else 60
                    self.assertEqual([frame(v)['passed'] for v in (hit-1,hit)],[0,1])
                    self.assertEqual(frame(hit)['offset'],60)

    def test_graphic_switches(self):
        for i,trigger in [(7,120),(7,240),(17,60),(20,60),(20,120),(24,120),(24,135),(24,150),(24,165),(29,240),(29,300)]:
            def panel_at(t):
                return panel(i,t,score037.state(1,t)['layers']).tobytes()
            self.assertNotEqual(panel_at(trigger-1),panel_at(trigger))
        self.assertNotEqual(panel(17,60,0).tobytes(),panel(20,60,0).tobytes())
