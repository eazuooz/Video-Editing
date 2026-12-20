import math
import unittest
import flip166 as m


class Dance(unittest.TestCase):
    def test_rest_and_raised_hands(self):
        report=m.report()
        self.assertEqual(report['rightPeak'],[30,45])
        self.assertGreater(report['changedCells'],80)
        self.assertEqual(report['feet'],[[18,42],[30,42]])
        self.assertEqual(len(report['rightHands']),12)
        for t in range(121):
            for side in ('left','right'):
                self.assertEqual(m.joints(t)[side+'Toe'],m.joints(0)[side+'Toe'])

    def test_links_do_not_stretch(self):
        for d in (False,True):
            for t in range(121):
                p=m.joints(t,d)
                for k in ('left','right'):
                    for a,b,length in [('Shoulder','Elbow',6),('Elbow','Hand',6),
                                       ('Hip','Knee',7.8),('Knee','Toe',7.8)]:
                        self.assertAlmostEqual(math.dist(p[k+a],p[k+b]),length)
                for yaw in (-70,0,45,90):
                    for v in p.values():
                        x,y=m.pixel(v,yaw)
                        self.assertTrue(1<x<46 and 1<y<47)

    def test_costume_only(self):
        for t in range(121):
            a,b=m.sample(t),m.sample(t,'berry')
            self.assertNotEqual(a.pop('apron'),b.pop('apron'))
            self.assertEqual(a,b)

    def test_retime_and_export(self):
        for t in [0,60,120]:
            self.assertEqual(m.joints(t),m.joints(t,True))
        for t in [30,90]:
            self.assertEqual(m.joints(t),m.joints(t+15,True))
        self.assertEqual([m.cel(t) for t in (0,9,10,119,120)],[0,0,1,11,0])
        for d in (False,True):
            for t in range(120):
                self.assertLess(m.phase(t,d),m.phase(t+1,d))

    def test_validation(self):
        for tick in [-1,121,True,1.5]:
            with self.assertRaises(ValueError):m.sample(tick)
        for pt in [(100,0,1),(0,44,0),(1,math.inf,0)]:
            with self.assertRaises(ValueError):m.pixel(pt)
        with self.assertRaises(ValueError):m.sample(30,'teal')
