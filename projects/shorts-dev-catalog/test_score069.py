import unittest
from math import sin,cos,radians,dist
from score069 import STEPS,TICKS,VIEWS,pose,testposes
from catch069 import RADIUS

def project(s,x,y,z=0.):
    pitch,yaw=radians(s['pitch']),radians(s['yaw'])
    dx=x-s['center'][0];dy=y-s['center'][1];scale=902/s['size']
    u=dx*cos(yaw)-z*sin(yaw)
    v=dx*sin(pitch)*sin(yaw)+dy*cos(pitch)+z*sin(pitch)*cos(yaw)
    return 451+scale*u,451-scale*v


class CatchShots(unittest.TestCase):
    def test_clock(self):
        for i,last in TICKS.items():
            self.assertEqual(pose(i,0)['clock'],STEPS[i][0])
            self.assertEqual(pose(i,last)['clock'],STEPS[i][1])
            for t in range(last+1):
                p=pose(i,t)
                self.assertEqual(p['clock'],int(round(p['seconds']*60,6)))
                self.assertEqual(p['live'],p['opening']<=p['clock']<=p['closing'])
                self.assertEqual(p['status']=='waiting',p['clock']<p['arrival'])

    def test_visibility(self):
        for i,last in TICKS.items():
            for t in range(last+1):
                p=pose(i,t)
                for name,r in [('ball',RADIUS),('wrist',.013)]:
                    if name=='ball' and not p['visible']: continue
                    x,y=project(p,*p[name])
                    d=r*902/p['size']
                    self.assertTrue(14+d<x<888-d and 92+d<y<674-d,(i,t,x,y))

    def test_posture_and_window(self):
        a=pose(5,60)
        b=pose(23,60)
        self.assertEqual((a['clock'],a['wrist'],a['ball']),(b['clock'],b['wrist'],b['ball']))
        self.assertEqual((a['status'],b['status']),('got','early'))
        self.assertFalse(a['linked'])
        self.assertLess(a['wrist'][1],a['ball'][1]-.15)
        self.assertFalse(pose(24,60)['visible'])

    def test_boundary(self):
        self.assertTrue(pose(28,60)['linked'])
        self.assertEqual(pose(29,60)['status'],'late')
        self.assertFalse(pose(29,60)['linked'])

    def test_arrival_heights(self):
        self.assertEqual([pose(47,t)['guess']for t in (0,30,60)],[0,1,2])
        for i in (37,38):
            p=pose(i,60)
            self.assertAlmostEqual(abs(p['ball'][1]-.043-p['wrist'][1]),.19)
            self.assertFalse(p['linked'])
        for i in (46,47,53,56,57,67):
            p=pose(i,TICKS[i])
            self.assertTrue(p['linked'])
            self.assertAlmostEqual(p['ball'][0]-p['wrist'][0],RADIUS)
            self.assertAlmostEqual(p['ball'][1]-p['wrist'][1],.043)

    def test_hand_velocity(self):
        self.assertGreater(dist(pose(33,14)['wrist'],pose(33,15)['wrist']),.40)
        sample=[pose(56,t)['wrist'][1] for t in range(0,61,15)]
        first=pose(51,60)['wrist'][1]-pose(51,0)['wrist'][1]
        self.assertGreater(sample[1]-sample[0],first*2)
        self.assertAlmostEqual(first,sample[-1]-sample[-2])

    def test_probe_set(self):
        self.assertEqual(set(range(1,14)),set(row['view'] for row in testposes()))
        self.assertEqual(set(VIEWS),set(row['id'] for row in testposes()))

if __name__=='__main__': unittest.main()
