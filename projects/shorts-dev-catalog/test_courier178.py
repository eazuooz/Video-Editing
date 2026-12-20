import unittest
from math import hypot
import courier178 as m


class Courier(unittest.TestCase):
    def test_keys(self):
        for t,a,b,h in m.KEYS:
            for case in ('tween','sample','hold'):
                r=m.frame(case,t)
                self.assertEqual((r['arm'],r['bend'],r['hip']),(a,b,h))
        self.assertEqual(m.frame('hold',29)['arm'],10)
        self.assertLess(m.frame('sample',6)['hip'],0)
        self.assertGreater(m.frame('tween',6)['hip'],0)

    def test_joints(self):
        for case in m.CASES:
            for i in range(61):
                r=m.frame(case,i)
                hip=r['hip']
                for x0,y0,x1,y1,n in [
                    (hip+105,865,r['kneeX'],r['kneeY'],440),
                    (r['toe'],85,r['kneeX'],r['kneeY'],440),
                    (hip-105,865,r['otherX'],r['otherY'],440),
                    (-175,85,r['otherX'],r['otherY'],440),
                    (hip+200,1320,r['elbowX'],r['elbowY'],320),
                    (r['elbowX'],r['elbowY'],r['wristX'],r['wristY'],290)]:
                    self.assertAlmostEqual(hypot(x1-x0,y1-y0),n,delta=1.45)

    def test_pose_and_intent(self):
        self.assertEqual(m.report()['selected'],['west','pause','east'])
        self.assertEqual(m.find((35,55),0),'wave')
        self.assertEqual(m.score((75,83),600,'pause'),3600)
        self.assertEqual(m.score((75,83),600,'east'),50)
        self.assertEqual([m.frame('path',i)['choice'] for i in (0,19,20,39,40)],
                         ['pause','pause','west','west','east'])

    def test_pose_blend(self):
        for case,peak in [('direct',72),('blend',9)]:
            r=[m.frame(case,t)['hip']for t in range(29,39)]
            self.assertEqual(max(b-a for a,b in zip(r,r[1:])),peak)
            self.assertEqual((r[0],r[-1]),(86,158))

    def test_contacts(self):
        self.assertEqual(m.report()['ankleShiftMm'],[120,0])
        for t in range(61):
            self.assertEqual(m.frame('lock',t)['toe'],175)
            self.assertEqual(m.frame('lock',t)['hip'],m.frame('drift',t)['hip'])

    def test_invalid(self):
        for case,t in [('drift',61),('lock',-1),('wave',0),('hold',True)]:
            with self.assertRaises(ValueError):m.frame(case,t)
        with self.assertRaises(ValueError):m.knee((0,0),(881,0))
        with self.assertRaises(ValueError):m.find((0,1),601)
