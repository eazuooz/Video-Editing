import unittest
from math import dist
import pond076 as scene
import flock076 as s

class TestPondTransition(unittest.TestCase):
    def test_stages_meet(self):
        self.assertEqual(scene.lane_sample(0,1)[0],scene.group_sample(0)[0])
        self.assertEqual(scene.group_sample(10)[0],scene.circling(0)[0])
        self.assertEqual(scene.circling(2)[0],scene.walk(scene.DOCK,0)[0])
        self.assertEqual(scene.walk(scene.DOCK,3)[0],s.BERTHS[0])

    def test_wait_inside_station(self):
        for j in range(151):
            pos,_=scene.circling(j/150)
            self.assertEqual(tuple(map(round,pos)),scene.WAIT)
            self.assertLessEqual(dist(pos,s.GOAL),2)

    def test_lane_offsets(self):
        a=list(scene.entries(.96))
        b=list(scene.entries(.77))
        self.assertEqual(len(a),18)
        self.assertAlmostEqual(dist(a[4][2],b[1][2]),0)
        self.assertEqual(len(list(scene.entries(1.1))),15)
        self.assertGreater(min(dist(p[2],q[2])for i,p in enumerate(a)for q in a[i+1:]),1.)
        with self.assertRaises(ValueError):list(scene.entries(1,0))

    def test_arrows_descend(self):
        dirs=dict(scene.arrows())
        self.assertEqual(set(dirs),s.POND-{s.GOAL})
        for p,q in dirs.items():
            self.assertEqual(dist(p,q),1)
            self.assertEqual(scene.FLOW[p],scene.FLOW[q]+1)
        self.assertEqual(dirs[(2,3)],(2,4))
        self.assertEqual(scene.WAY[6],(2,4))

    def test_cost_tie(self):
        costs={p:f for p,g,h,f in scene.candidates()}
        self.assertEqual(costs,{(3,6):3,(4,7):3,(5,6):5,(4,5):5})
        self.assertEqual(scene.DOCK[1],(3,6))
        self.assertEqual(scene.DOCK[-1],(3,8))

    def test_small_sideways_motion(self):
        for j in range(1001):
            t=j/100
            p,_=scene.group_sample(t)
            ideal,_=scene.walk(scene.APPROACH,t)
            self.assertLess(dist(p,ideal),.28)
            self.assertIn(tuple(map(round,p)),s.POND)
        self.assertLess(scene.group_sample(2)[0][0],3.75)
        with self.assertRaises(ValueError):scene.walk(scene.DOCK,3.01)
