"""Regression cases for the observation lab and the network tag model."""
import copy
import unittest
from series import P,Q,read,sha
from cue038 import timeline_clips,pose
import score038
import tag039

class ObservationLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(P/'plans/038.json')
        ref=read(P/'trials/038-input.json')
        f=Q/'038'/ref['sourceStudy']
        assert sha(f)==ref['studySha']
        cls.limits=read(f)
        gate=read(P/'trials/038-voice-gate.json')
        path=Q/'038'/gate['timingPath']
        assert sha(path)==gate['timing']
        cls.frames=read(path)['cues']

    def test_wrong_game_frame_clock_rejected(self):
        take=copy.deepcopy(self.plan['gameShots']['G1'])
        count=2*len(take['cuts'][0]['pts'])
        valid=timeline_clips('G1',take,self.limits,count)
        self.assertEqual(valid[::2],valid[1::2])
        with self.assertRaises(AssertionError):
            timeline_clips('G1',take,self.limits,count+1)
        take['cuts'][0]['pts'][3]+=1
        with self.assertRaises(AssertionError):
            timeline_clips('G1',take,self.limits,count)

    def test_parallax_distance_ratio(self):
        for tick in range(101):
            x,y,*_=score038.measured(score038.pose(9,tick))
            self.assertAlmostEqual(540-x,10*(540-y))
        self.assertEqual((x,y),(360,522))

    def test_adjacent_cell_wins_before_crossing(self):
        c=self.frames[25]
        edge=c['edges']['nearest']
        for delta,expected in [(-1,0),(0,1),(1,1)]:
            row=pose(26,edge+delta,c['count'],c['edges'])
            self.assertEqual(score038.measured(row)[2],expected)
            t=row['tick']/100
            self.assertLess(.3+.66*t*t*(3-2*t),1)

    def test_independent_ray_sums(self):
        from math import exp
        for i,total in [(42,0),(44,.4),(45,2)]:
            values=[score038.measured(score038.pose(i,t))[-1] for t in range(101)]
            self.assertEqual(values[0],1)
            self.assertEqual(values[-1],round(exp(-total),6))
            self.assertEqual(values,sorted(values,reverse=True))

    def test_all_displayed_frames_have_one_source(self):
        for c in self.frames:
            self.assertEqual(c['samples']+c['silence'],400*c['count'])
            self.assertEqual(c['count'],len(c.get('views',[]))+len(c.get('sourcePts',[])))
            self.assertNotEqual('views' in c,'sourcePts' in c)

    def test_tag_is_not_always_awarded(self):
        now,on_time,boundary,past,expired=tag039.verify_tag()
        self.assertFalse(now['atArrival'])
        self.assertTrue(now['fromHistory'] and on_time['atArrival'] and boundary['fromHistory'])
        self.assertFalse(past['fromHistory'])
        self.assertIsNone(expired['fromHistory'])
