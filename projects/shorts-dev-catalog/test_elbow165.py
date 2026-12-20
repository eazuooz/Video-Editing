import json
import math
import unittest

import elbow165 as m


class Sleeve(unittest.TestCase):
    def near(self, point, target):
        self.assertLess(math.dist(point,target),1e-8)

    def test_bind_topology_and_weights(self):
        self.assertEqual((len(m.BIND),len(m.FACES)),(72,128))
        self.assertTrue(all(0<=w<=1 for w in m.LOWER))
        self.assertEqual(m.LOWER[::8],(0,0,0,.25,.5,.75,1,1,1))
        self.assertTrue(any(set(m.EDGE)<=set(face) for face in m.FACES))
        for face in m.FACES:
            self.assertEqual(len(set(face)),3)
            self.assertTrue(all(0<=i<len(m.BIND) for i in face))
        for mode in m.CASES:
            f=m.frame(mode,0)
            for a,b in zip(f['vertices'],m.BIND,strict=True):
                self.near(a,b)
            self.assertEqual(f['cuffEdge'],10)

    def test_shoulder_drives_entire_chain(self):
        for t in range(61):
            p=m.frame('lift',t)
            a=math.radians(p['lift'])
            self.near(p['hand'],[80*math.cos(a),80*math.sin(a),0])
            for (x,y,z),v in zip(m.BIND,p['vertices'],strict=True):
                self.near(v,[x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z])
        self.near(m.frame('lift',60)['elbow'],[0,40,0])

    def test_fixed_target_and_unreachable_case(self):
        for mode in m.CASES:
            for tick in range(61):
                f=m.frame(mode,tick)
                self.assertAlmostEqual(math.dist(f['shoulder'],f['elbow']),40)
                self.assertAlmostEqual(math.dist(f['elbow'],f['hand']),40)
                if mode=='pin':
                    self.near(f['hand'],m.TARGET)
                    self.assertLessEqual(f['elbow'][1],0)
                elif mode=='reach':
                    self.assertAlmostEqual(f['miss'],-f['shoulder'][0])
                    self.assertEqual(f['bend'],0)
                else:
                    self.assertIsNone(f['target'])
                    self.assertIsNone(f['miss'])
        self.near(m.frame('pin',60)['elbow'],[48,-24,0])
        self.near(m.frame('reach',60)['hand'],[70,0,0])

    def test_bend_blends_positions_not_angles(self):
        f=m.frame('bend',60)
        self.near(f['hand'],[40,40,0])
        self.near(f['vertices'][m.SEAM[0]],[35,5,0])
        self.near(f['vertices'][m.SEAM[1]],[45,-5,0])
        self.assertAlmostEqual(f['seamSpan'],10*math.sqrt(2))
        self.assertLess(f['seamSpan'],m.frame('bend',0)['seamSpan'])
        # The span shown from the front shrinks, not the full depth of the tube.
        self.assertEqual(math.dist(f['vertices'][34],f['vertices'][38]),20)

    def test_one_wrong_vertex_only(self):
        for t in range(61):
            good,bad=m.frame('bend',t),m.frame('bad',t)
            for k in ('shoulder','hand','elbow','lift','bend','seamSpan'):
                self.assertEqual(good[k],bad[k])
            def changed(key):
                return [j for j,(x,y) in enumerate(zip(good[key],bad[key],strict=True)) if x!=y]
            self.assertEqual(changed('lowerWeights'),[68])
            self.assertEqual(changed('vertices'),[68] if t else [])
            self.assertAlmostEqual(good['cuffEdge'],10)
        self.near(good['vertices'][60],[50,30,0])
        self.near(good['vertices'][68],[50,40,0])
        self.near(bad['vertices'][68],[80,-10,0])
        self.assertAlmostEqual(bad['cuffEdge'],50)
        self.assertAlmostEqual(bad['cuffEdge']/good['cuffEdge'],5)
        self.assertNotAlmostEqual(math.dist(good['vertices'][68],bad['vertices'][68]),50)

    def test_performance_uses_same_rig(self):
        for t in range(61):
            a,b=m.frame('bend',t),m.frame('pause',t)
            self.assertEqual(a['lowerWeights'],b['lowerWeights'])
            if t<=30:
                self.assertEqual(b['bend'],0)
            if t in (0,60):
                self.assertEqual(a['vertices'],b['vertices'])
        self.assertEqual(m.frame('bend',30)['bend'],45)
        self.assertEqual(m.frame('pause',45)['vertices'],m.frame('bend',30)['vertices'])

    def test_inputs_and_evidence(self):
        for mode,t in (('unknown',0),('pin',-1),('bad',True),('bend',1.),('reach',61)):
            with self.assertRaises(ValueError):
                m.frame(mode,t)
        data=m.report()
        self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        self.assertEqual(data['cuff']['wrongEdge'],50)
        self.assertEqual(data['reach']['miss'],10)
        self.assertEqual(data['pin']['miss'],0)
        self.assertTrue(data['performance']['sameEnd'])


if __name__=='__main__':
    unittest.main()
