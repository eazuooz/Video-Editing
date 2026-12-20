"""CPU-only fixtures for the mechanical tripod walker."""
import json
from math import cos, dist, inf, nan, radians, sin
import unittest
import gait125 as g


class Placement(unittest.TestCase):
    def test_compare_carry_and_plant(self):
        for t in range(25):
            c=g.comparison(t)
            self.assertEqual(c['bodyTravel'],t*.5)
            self.assertEqual(c['frozenSlip'],t*.5)
            self.assertEqual(c['lockedSlip'],0)
            self.assertEqual(c['frozen']['hip'],c['locked']['hip'])
            self.assertEqual(c['frozen']['foot'],[48+t*.5,0,46])
            self.assertEqual(c['locked']['foot'],[48,0,46])

    def test_threshold_and_order(self):
        self.assertEqual(g.state(23)['legs']['LF']['lag'],11.5)
        for t in range(1,241):
            s=g.state(t)
            launches={n for n,p in s['legs'].items() if p['phase']=='launch'}
            group='A' if (t//24)%2 else 'B'
            self.assertEqual(launches,set(g.TRIPODS[group]) if t%24==0 else set())
            for n in launches:
                p=s['legs'][n]
                self.assertEqual(p['lag'],12)
                self.assertEqual(p['goal'][0]-p['foot'][0],24)
                self.assertEqual(s['tick'],p['launch'])
                landed=g.state(t+16)['legs'][n]
                self.assertEqual(landed['phase'],'land')
                self.assertEqual(landed['foot'],p['goal'])

    def test_fixed_in_world_and_no_double_swing(self):
        for terrain in (False,True):
            old=g.state(0,raised=terrain)['legs']
            for t in range(1,301):
                frame=g.state(t,raised=terrain)
                self.assertIn(len(frame['contacts']),(3,6))
                if len(frame['contacts'])==3:
                    self.assertIn(frame['contacts'],g.TRIPODS.values())
                for n,leg in frame['legs'].items():
                    self.assertGreaterEqual(leg['gap'],0)
                    self.assertEqual(leg['contact'],leg['gap']==0)
                    if old[n]['contact'] and leg['contact']:
                        self.assertEqual(old[n]['foot'],leg['foot'])
                    if leg['phase']=='swing':
                        self.assertEqual(leg['goal'],old[n]['goal'])
                old=frame['legs']

    def test_clear_the_high_edge(self):
        rise=[g.state(t,raised=True)['legs']['LF']['foot'] for t in range(24,41)]
        self.assertEqual(rise[0],[48,0,46])
        self.assertEqual(rise[8],[60,20,46])
        self.assertEqual(rise[-1],[72,8,46])
        self.assertEqual(g.state(32)['legs']['LF']['foot'],[60,12,46])
        actual=g.report()['step']
        self.assertEqual(actual['straightAtEdge'],6)
        self.assertEqual(actual['straightShort'],2)
        self.assertEqual(actual['clearance'],12)
        crosses=[]
        for n in g.state(0)['legs']:
            feet=[g.state(t,raised=True)['legs'][n]['foot'] for t in range(301)]
            for p,q in zip(feet,feet[1:]):
                if p[0]<66<=q[0]:
                    crosses.append(n)
                    self.assertEqual((p[1],q[1]),(20,20))
        self.assertCountEqual(crosses,g.state(0)['legs'])

    def test_seek_reproducible_native_json(self):
        p=g.state(56,raised=True)
        p['legs']['RF']['goal'][0]=999
        self.assertEqual(g.state(56,raised=True)['legs']['RF']['goal'][0],84)
        for value in (g.report(),g.comparison(24),g.state(131,raised=True)):
            self.assertEqual(json.loads(json.dumps(value,allow_nan=False)),value)
        result=g.report()
        result['tripods']['A'].clear()
        self.assertEqual(g.report()['tripods']['A'],['LF','RM','LR'])


class Kinematics(unittest.TestCase):
    def closure(self,leg):
        hip,knee,foot=(leg[key] for key in ('hip','knee','foot'))
        self.assertAlmostEqual(dist(hip,knee),30,places=8)
        self.assertAlmostEqual(dist(knee,foot),40,places=8)
        yaw=radians(leg['yawDegrees'])
        def forward(p,length,pitch):
            a=radians(pitch)
            return [p[0]+length*cos(a)*cos(yaw),p[1]+length*sin(a),p[2]+length*cos(a)*sin(yaw)]
        k=forward(hip,30,leg['pitchDegrees'])
        f=forward(k,40,leg['pitchDegrees']+leg['kneeDegrees']-180)
        self.assertLess(dist(knee,k),1e-8)
        self.assertLess(dist(foot,f),1e-8)
        self.assertAlmostEqual(dist(leg['target'],foot),leg['miss'])

    def test_neutral_and_both_sides_on_the_step(self):
        self.assertEqual(g.report()['triangle'],dict(upper=30,lower=40,distance=50,kneeDegrees=90))
        for t in range(301):
            for leg in g.state(t,raised=True)['legs'].values():
                self.assertTrue(leg['reachable'])
                self.assertEqual(leg['target'],leg['foot'])
                self.closure(leg)

    def test_limits_keep_the_failed_target(self):
        far=g.report()['limit']
        self.assertFalse(far['reachable'])
        self.assertEqual((far['requested'],far['used'],far['miss']),(80,70,10))
        self.assertAlmostEqual(far['foot'][1],5)
        for d,used,miss in ((5,10,5),(10,10,0),(70,70,0),(80,70,10)):
            leg=g.solve([0,0,0],[0,-d,0])
            self.assertEqual(leg['target'],[0,-d,0])
            self.assertEqual(leg['foot'],[0,-used,0])
            self.assertEqual(leg['reachable'],miss==0)
            self.assertEqual(leg['miss'],miss)
            self.closure(leg)

    def test_bad_inputs(self):
        for t in (-1,True,1.5):
            with self.assertRaises(ValueError):
                g.state(t)
        with self.assertRaises(ValueError):
            g.state(1,raised=1)
        with self.assertRaises(ValueError):
            g.comparison(25)
        for point in (None,[0,0,0],[0,0],[0,0,nan],[True,2,3],[inf,0,0]):
            with self.assertRaises(ValueError):
                g.solve([0,0,0],point)
