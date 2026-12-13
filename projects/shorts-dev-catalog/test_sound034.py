"""Regressions for the comparisons in episode 034. No new media or GPU jobs."""
import unittest
import score034 as lab
from signals034 import check_parts
from cue034 import timeline_clips

class Listening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.signals=lab.examples()

    def test_one_signal_repeated_cannot_pass_a_comparison(self):
        for i,slot in lab.slots.items():
            with self.subTest(i=i):
                parts=[(r['asset'],self.signals[r['asset']]) for r in slot['items']]
                check_parts(i,parts)
                if len(parts)>1:
                    with self.assertRaises(AssertionError):
                        check_parts(i,[(key,parts[0][1]) for key,x in parts])

    def test_gain_alone_cannot_model_muffling(self):
        x=self.signals['quiet']
        with self.assertRaises(AssertionError):
            check_parts(7,[('quiet',x),('distant',x*.5)])

    def test_approach_is_audibly_higher(self):
        with self.assertRaises(AssertionError):
            check_parts(12,[(k,self.signals[r]) for k,r in zip(
                ('coming','still','going'),('going','still','coming'))])

    def test_wall_and_open_ending_keep_the_same_footstep(self):
        step=self.signals['open']
        self.assertTrue((step[:1152]==self.signals['hard'][:1152]).all())
        for i,slot in lab.slots.items():
            for a,b in zip(slot['items'],slot['items'][1:]):
                boundary=(a['stopFrame']+b['firstFrame'])//2
                self.assertEqual(lab.example(i,boundary-1)[0],a)
                self.assertEqual(lab.example(i,boundary)[0],b)
            if i==12:continue
            for r in slot['items']:
                contact=r['firstFrame']
                self.assertLess(lab.example(i,contact-1)[1]['t'],0)
                self.assertEqual(lab.example(i,contact)[1]['t'],0)
                self.assertGreater(lab.example(i,contact+1)[1]['t'],0)

    def test_preserve_source_speed_and_reject_replay(self):
        pts=[1536000+512*j for j in range(6)]
        cut=dict(window='G1',shot='G1',square=[430,0,1060],pts=pts)
        def frames(count):
            return timeline_clips('G1',dict(cuts=[cut]),dict(items=[cut],scale='1/15360'),count)
        self.assertEqual(frames(11),[pts[k//2]for k in range(11)])
        with self.assertRaises(AssertionError):frames(13)
        pts[2]=pts[1]
        with self.assertRaises(AssertionError):frames(8)
