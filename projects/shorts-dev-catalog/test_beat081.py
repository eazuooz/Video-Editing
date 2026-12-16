import unittest
from beat081 import plan,from_frame,INTERVAL,PER_FRAME

class TestClap(unittest.TestCase):
    def test_adjacent_samples(self):
        for remaining in (1,11999,12000,12001,24000):
            event=plan(3*INTERVAL-remaining)
            self.assertEqual(event.skipped,remaining<12000)
            self.assertEqual(event.target,(4 if event.skipped else 3)*INTERVAL)
            self.assertGreaterEqual(event.multiplier,2/3)
            self.assertLessEqual(event.multiplier,2)

    def test_whole_phase(self):
        for sample in range(INTERVAL):
            cue=plan(sample)
            self.assertGreater(cue.target,sample)
            self.assertEqual(cue.target%INTERVAL,0)
            self.assertEqual(cue.position(sample-1),0)
            self.assertGreater(cue.position(sample+1),0)
            self.assertLess(cue.position(cue.target-1),1)
            self.assertEqual(cue.position(cue.target),1)
            self.assertEqual(cue.position(cue.target+1),1)
            self.assertLessEqual(cue.multiplier,2)

    def test_frame_scenarios(self):
        for frame,normal,guarded in [(60,90,90),(69,90,90),(75,90,90),(76,90,120),(89,90,120),(90,120,120)]:
            self.assertEqual(from_frame(frame,False).target,normal*PER_FRAME)
            self.assertEqual(from_frame(frame).target,guarded*PER_FRAME)
        self.assertEqual(from_frame(89,False).multiplier,30)
        self.assertEqual(from_frame(75).multiplier,2)
        self.assertEqual(from_frame(69).position(90*PER_FRAME),1)

    def test_bad_clock(self):
        for bad in (-1,1.5,True,None):
            with self.assertRaises(ValueError):plan(bad)
