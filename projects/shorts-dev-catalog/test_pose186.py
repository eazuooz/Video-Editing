import unittest
import pose186 as clock


class Study(unittest.TestCase):
    def test_clock(self):
        r=clock.report()
        self.assertEqual(r['intervals']['24'],[3,2]*12)
        self.assertEqual(r['intervals']['12'],[5]*12)
        self.assertEqual(r['intervals']['4'],[15]*4)
        self.assertEqual(r['intervals']['60'],[1]*60)
        self.assertEqual(r['beltSteps'],[12,60])
        self.assertEqual(r['poseTurns'],[60,6])

    def test_input(self):
        self.assertEqual(clock.report()['firstAirborne'],[15,12])
        for t in range(61):
            a,b=clock.frame('jump',t).values()
            self.assertEqual(a['pose'],b['pose'])
            if t%5==0:self.assertEqual(a['lift'],b['lift'])
            if t<=11:self.assertEqual(a['lift']+b['lift'],0)

    def test_contact(self):
        for c in clock.CASES:
            for t in range(61):
                for bird in clock.frame(c,t).values():
                    self.assertEqual(min(bird['ay'],bird['by']),0)
                    self.assertTrue(0<=t-bird['hold']<60/bird['rate'])
                    self.assertLessEqual(bird['lift'],428)
        for t in range(31):
            bird=clock.strip('compare',t,1)
            self.assertEqual(bird['ax']+bird['belt'],320)

    def test_one_factor(self):
        for case,key in [('ink','tint'),('line','stroke'),('layer','shadow'),('floor','belt'),('turn','yaw')]:
            changed=set()
            for t in range(60):
                a,b=clock.frame(case,t).values()
                changed|={k for k in a if a[k]!=b[k]}
            self.assertEqual(changed,{key})

    def test_bad_clock(self):
        for t in (-1,.5,61,True):
            with self.assertRaises(ValueError):clock.frame('keys',t)
        with self.assertRaises(ValueError):clock.sample(12,13)
