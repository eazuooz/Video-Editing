import unittest
from score081 import LIVE,TICKS,VIEWS,pose,testposes,time_pair,schedule
from math import isclose

class TimingOnStage(unittest.TestCase):
    def test_live_is_one_to_one(self):
        for i,(a,b) in LIVE.items():
            self.assertEqual(list(range(a,b+1)),[time_pair(i,t)for t in range(TICKS[i]+1)])

    def test_different_starts_meet(self):
        for i in (6,22,61,95,98):
            a,b,l,r=schedule(i)
            self.assertEqual((60,69,90,90),(a,b,l,r))
            end=pose(i,TICKS[i])['stats']
            self.assertEqual(end[6:8],[1.,1.])
            self.assertAlmostEqual(end[10],10/7)
            self.assertTrue(all(q<1 for q in pose(i,TICKS[i]-1)['stats'][6:8]))

    def test_equal_speed_exposes_gap(self):
        a,b,l,r=schedule(18)
        self.assertEqual((l-a,r-b),(30,30))
        self.assertEqual(pose(18,TICKS[18])['stats'][6:8],[1.,.7])

    def test_hands_stay_separate_until_contact(self):
        count=0
        for i,last in TICKS.items():
            for t in range(last+1):
                s=pose(i,t)
                self.assertTrue(s['marks'])
                if s['flags']!=0:continue
                for j in (0,1):
                    a,b=s['marks'][j*6:j*6+3],s['marks'][j*6+3:j*6+6]
                    self.assertEqual(a[1:],b[1:])
                    self.assertEqual(isclose(a[0],b[0]),s['stats'][4+j]>=s['stats'][2+j])
                    self.assertLessEqual(a[0],b[0])
                    count+=1
        self.assertGreater(count,1000)

    def test_half_beat_and_one_frame(self):
        self.assertEqual(schedule(79),(75,76,90,120))
        self.assertEqual(schedule(69),(89,89,90,90))
        self.assertEqual(schedule(86),(89,89,120,120))
        self.assertEqual(pose(72,0)['stats'][6:8],[0.,1.])
        self.assertAlmostEqual(pose(86,0)['stats'][10],30/31)

    def test_two_lights(self):
        for t in range(TICKS[95]+1):
            m=pose(95,t)['marks']
            self.assertEqual(all(isclose(l,r,abs_tol=1e-6)for l,r in zip(m[:3],m[3:])),t==TICKS[95])

    def test_cue_coverage(self):
        self.assertEqual(len(VIEWS),86)
        self.assertEqual(set(VIEWS.values()),set(range(1,29)))
        self.assertEqual(len(list(testposes())),430)
        for bad in [(1,1),(86,-1),(0,0),(98,90)]:
            with self.assertRaises(ValueError):pose(*bad)

if __name__=='__main__':unittest.main()
