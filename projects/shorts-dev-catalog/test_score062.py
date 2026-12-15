import unittest
from math import dist, hypot
import score062 as s

def last(i):
    return s.pose(i,s.TICKS[i])


class MailRoute(unittest.TestCase):
    def test_complete_trial(self):
        self.assertEqual(s.GAME,{1,2,13,14,33,34,51,52,66,67,75,76})
        frames={(p['id'],p['tick'])for p in s.testposes()}
        for i,end in s.TICKS.items():
            self.assertTrue({(i,0),(i,end)}<=frames)
        with self.assertRaises(ValueError):
            s.pose(1,0)
        with self.assertRaises(ValueError):
            s.pose(3,s.TICKS[3]+1)

    def test_shift_without_distortion(self):
        self.assertEqual(last(22)['corners'],[1,1,2,1,2,2,1,2])
        self.assertEqual(last(23)['corners'],[1.5,1,2.5,1,2.5,2,1.5,2])
        self.assertEqual(last(24)['corners'],[1.5,1.5,2.5,1.5,2.5,2.5,1.5,2.5])

    def test_parallel_and_bottom_fixed(self):
        for i in range(26,33):
            for tick in range(s.TICKS[i]+1):
                x,y,u,v,a,b,c,d=s.pose(i,tick)['corners']
                self.assertAlmostEqual(u-x,a-c)
                self.assertAlmostEqual(v-y,b-d)
                self.assertAlmostEqual(hypot(u-x,v-y),1+s.ease(i-26+tick/s.TICKS[i]))
        for a,b in zip(last(28)['corners'][:4], last(29)['corners'][:4]):
            self.assertAlmostEqual(a,b)
        self.assertGreater(dist(last(28)['corners'][4:6],last(29)['corners'][4:6]),.5)

    def test_exact_ratios(self):
        for i in (50,59,63,64,65):
            n,f=last(i)['nearRow'],last(i)['farRow']
            self.assertAlmostEqual(dist(n[:2],n[2:]),4)
            self.assertAlmostEqual(dist(f[:2],f[2:]),12)
        self.assertEqual(last(50)['nearRow'],[-2,2,2,2])
        self.assertEqual(last(59)['farRow'],[-6,6,6,6])
        self.assertEqual(last(50)['far'],0)
        self.assertEqual(last(55)['far'],1)

    def test_motion_and_flat_map(self):
        self.assertEqual(last(11)['scale'],.6)
        self.assertEqual(last(43)['sweep'],6)
        self.assertEqual(last(69)['height'],0)
        self.assertEqual(last(74)['height'],1)
        self.assertEqual(last(74)['pitch'],50)
        for field,begin,end in [('travel',5,12),('ink',60,65),('sweep',41,43)]:
            samples=[s.pose(i,t)[field] for i in range(begin,end+1) for t in range(s.TICKS[i]+1)]
            self.assertEqual(samples,sorted(samples))
            self.assertLess(samples[0],samples[-1])
