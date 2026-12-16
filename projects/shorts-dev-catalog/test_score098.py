import unittest
from score098 import *
from notes098 import events


class Score(unittest.TestCase):
    def test_camera_limits(self):
        for i,last in TICKS.items():
            for k in range(last+1):
                row=pose(i,k)
                for j,name in enumerate(['above','below']):
                    for point in markers(row,j):
                        x,y=project(row[name],point,j)
                        self.assertTrue(58<x<1022 and 28<y-j*540<512,(i,k,j,x,y))
                x,y=project(row['above'],[0.,1.3,2.28],0)
                self.assertGreater(y,7,(i,k,y))

    def test_event_alignment(self):
        self.assertEqual(len(SCENES),41)
        self.assertEqual(len(VIEWS),63)
        self.assertEqual(len(list(testposes())),370)
        for i,last in TICKS.items():
            n=last+47
            c=dict(id=i,shot='D',start=471,count=n,lead=5,samples=BODY[i]*400)
            seq=[tick_for(i,k,n,6,n-tail(i)-3) for k in range(n)]
            self.assertEqual(set(seq),set(range(last+1)))
            for j,e in enumerate(events(c)):
                k=e['offset']
                for step in range(55):
                    r=pose(i,seq[k+step])
                    self.assertEqual((r['repeat'],r['beat'],r['hz'],r['reach']),(j,step,e['hz'],e['u']))
                    self.assertAlmostEqual(r['pan'],path(approach(e['u'])).pan)
                self.assertEqual(pose(i,seq[k-1])['press'],0.)
                self.assertEqual(pose(i,seq[k+7])['press'],1.)
            with self.assertRaises(ValueError):
                tick_for(i,0,n,5,4+BODY[i])

    def test_door_crossing(self):
        for i in range(60,64):
            self.assertAlmostEqual(pose(i,TICKS[i])['reach'],pose(i+1,0)['reach'])
        self.assertTrue(pose(62,TICKS[62])['via'])
        self.assertFalse(pose(63,TICKS[63])['via'])
        self.assertGreater(pose(63,TICKS[63])['people'][0]['y'],0)
        for i in WALK:
            for k in range(TICKS[i]+1):
                r=pose(i,k)
                a=r['people'][0]
                if abs(a['y'])<.32:
                    self.assertTrue(2.12<a['x']<2.68)
                self.assertAlmostEqual((a['x'],a['y']),approach(r['reach']))
        self.assertEqual(pose(68,TICKS[68])['reach'],1.)
        self.assertTrue(pose(69,0)['via'])
        self.assertFalse(pose(69,TICKS[69])['via'])
