import unittest
from math import dist
from walk088 import pose, PALM, SHOULDER, lengths, TRACK, foot, STEP, STOP


class DoorMotion(unittest.TestCase):
    def test_stand(self):
        for name in ('stop','far','close','miss'):
            at=pose(name,78)
            self.assertAlmostEqual(at['feet'][1],.055)
            self.assertAlmostEqual(at['feet'][3],.055)
        self.assertGreater(pose('far',78)['error'],.1)
        self.assertLess(pose('close',78)['free'],-.1)
        self.assertLess(pose('stop',78)['error'],1e-6)
        self.assertGreater(pose('stop',78)['free'],.1)
        self.assertGreater(pose('miss',123)['error'],.6)

    def test_contact_during_forward_motion(self):
        for name in ('fixed','moving','slow'):
            rows=[r for t in range(181) if (r:=pose(name,t))['weight']==1]
            self.assertGreater(len(rows),10)
            self.assertLess(max(r['error']for r in rows),.00001)
            self.assertGreater(rows[-1]['z'],rows[0]['z'])
            self.assertGreater(rows[-1]['angle'],rows[0]['angle'])

    def test_layer_has_no_foot_effect(self):
        for i in range(181):
            a,b=pose('moving',i),pose('legs',i)
            for k in ('angle','hip','feet','z','grip'):
                self.assertEqual(a[k],b[k])
        self.assertGreater(pose('legs',67)['error'],.1)
        for j in (0,1):
            for k in range(5):
                pts=[foot(STOP+(2*k-j+i/20)*STEP,j) for i in range(21)]
                self.assertLess(max(dist(a,pts[0]) for a in pts),1e-8)

    def test_body_and_limb_ranges(self):
        a,b,c,d,_=lengths('R')
        for name in ('stop','fixed','moving','slow','button','reverse','push','damped'):
            for i in range(181):
                r=pose(name,i)
                self.assertGreater(r['free'],-1e-6)
                shoulder=TRACK+SHOULDER,r['hip']+.46973,r['z']+.00358
                self.assertAlmostEqual(dist(r['palm'],r['wrist']),PALM)
                self.assertLessEqual(dist(shoulder,r['wrist']),a+b+1e-6)
                for j in (0,2):
                    self.assertLess(dist((r['z'],r['hip']),r['feet'][j:j+2]),c+d)

    def test_reverse(self):
        def nearest(mode):
            return min(pose(mode,t)['free']for t in range(181))
        self.assertAlmostEqual(nearest('button'),nearest('reverse'))
        self.assertLess(nearest('wrong'),0)
        with self.assertRaises(ValueError):
            pose('reverse',181)
        with self.assertRaises(ValueError):
            pose('unknown',70)
