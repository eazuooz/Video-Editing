import unittest
from math import dist
from climb065 import lengths, stand, rotate_demo, solve_demo, slide, GRIP


class ClimbingPose(unittest.TestCase):
    def rigid(self,r):
        for j,side in enumerate(('R','L')):
            a,b,c,d=lengths(side)[:4]
            label='far' if j else 'near'
            arm=r[label+'Arm']
            leg=r[label+'Leg']
            elbow,palm=r.get('rails',[0]*4)[2*j:2*j+2]
            for chain,u,v,z in ((arm,a,b,[0,elbow,palm]),(leg,c,d,[0,0,0])):
                pts=[(chain[k*2],chain[k*2+1],z[k]) for k in range(3)]
                self.assertAlmostEqual(dist(*pts[:2]),u*r['size'])
                self.assertAlmostEqual(dist(*pts[1:]),v*r['size'])
            self.assertLess(arm[2],-.05)
            self.assertLess(leg[2],-.06)
        self.assertLessEqual(r['grip'][0],1e-7)

    def test_footholds_and_palm(self):
        for gap,size in ((.30,1.),(.34,1.),(.30,.88)):
            for mode in ('none','snap','blend'):
                for tick in range(61):
                    r=stand(tick/60,gap,size,mode)
                    self.rigid(r)
                    self.assertAlmostEqual(r['farArm'][5],GRIP+gap)
                    self.assertAlmostEqual(r['farLeg'][5]-.075*size,GRIP-2*gap)
                    self.assertLess(r['miss'],1e-7)
                self.assertAlmostEqual(r['grip'][1],GRIP+(.60*size if mode=='none' else 2*gap))

    def test_two_orders(self):
        for tick in range(61):
            self.rigid(rotate_demo(tick/60))
            self.rigid(solve_demo(tick/60))
        self.assertAlmostEqual(dist(rotate_demo(1)['nearArm'],solve_demo(0)['nearArm']),0.)
        self.assertAlmostEqual(solve_demo(1)['grip'][1],1.78)

    def test_final_frame(self):
        for mode,want in [('snap',80.496),('blend',.733)]:
            movement=dist(stand(59/60,mode=mode)['grip'],stand(1.,mode=mode)['grip'])
            self.assertAlmostEqual(1000*movement,want,delta=.001)

    def test_small_body_support(self):
        with self.assertRaises(ValueError):stand(0.,.34,.76)
        start=stand(1.,size=.76,short=True)
        self.assertGreater(start['miss'],.08)
        for k in range(61):
            r=stand(1.,size=.76,body=.11*k/60,short=True)
            self.rigid(r)
            for tag in ['nearLeg','farLeg']:
                self.assertEqual(r[tag][4:],start[tag][4:])
        self.assertAlmostEqual(r['miss'],0.)

    def test_slide_to_floor(self):
        for tick in range(241):
            r=slide(tick/60)
            self.rigid(r)
            self.assertEqual(r['landing'],tick==240)
            if tick>=120:
                self.assertGreater(min(r['rails'][1::2]),.12)
            for key in ['nearLeg','farLeg']:
                self.assertGreaterEqual(r[key][5],.075-1e-8)
                if tick==240:self.assertAlmostEqual(r[key][5],.075)
