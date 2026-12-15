import unittest
from math import dist
import json
import score076 as m
import flock076 as sim

def end(i):
    return m.pose(i,m.TICKS[i])

def props(state):
    a=state['things']
    return [a[j:j+9] for j in range(0,len(a),9)]

def yellow(state):
    duck,=[obj for obj in props(state) if obj[-1]==5]
    return tuple(a+b for a,b in zip((duck[0],duck[2]),state['offset']))

class TestPondScenes(unittest.TestCase):
    def test_one_pose_per_tick(self):
        self.assertEqual(len(m.TICKS),80)
        keys={(s['id'],s['tick'])for s in m.testposes()}
        for i,count in m.TICKS.items():
            for step in (0,count//2,count):
                self.assertIn((i,step),keys)
            for tick in range(count+1):
                a=m.pose(i,tick)
                self.assertEqual(a['yaw'],m.lens(i)[3], (i,tick))
                self.assertTrue(a['marks'])
                self.assertEqual(len(a['marks'])%3+len(a['things'])%9+len(a['lines'])%8,0)
                json.dumps(a,allow_nan=False)
        with self.assertRaises(ValueError):m.pose(1,0)

    def test_full_count_and_speed(self):
        s=end(10)
        self.assertEqual(len([x for x in props(s)if x[-1] in (5,6)]),18)
        self.assertEqual(s['stats'][-1],306)
        self.assertEqual(end(15)['stats'],[5000,200,5,5])

    def test_field_is_complete(self):
        self.assertEqual([end(i)['stats'][0]for i in (36,37,38,39)],[0,1,3,16])
        self.assertEqual(end(39)['stats'][1],73)
        self.assertEqual(end(40)['stats'],[72,72])
        self.assertEqual(end(43)['stats'],[8,8.,4.,8.])
        self.assertEqual(end(44)['stats'][2:],[4.,3.])
        self.assertEqual(end(46)['stats'],[12,12.,4.,8.])

    def test_cost_tie_and_steering(self):
        self.assertEqual(end(28)['stats'],[3,3,5,5])
        self.assertEqual(yellow(end(29)),(3.,8.))
        self.assertEqual(m.pose(49,0)['stats'],[.98])
        self.assertEqual(end(49)['stats'],[.44])
        self.assertEqual(end(49)['stats'],end(51)['stats'])
        self.assertEqual(end(55)['stats'][0],3)
        self.assertLess(yellow(end(58))[0],4.)
        self.assertGreater(yellow(end(62))[0],4.)
        x,z=yellow(end(66))
        self.assertTrue(x<4. and z>2.)

    def test_handover(self):
        self.assertEqual(end(75)['stats'][1],18)
        for i,j in [(76,77),(77,78),(78,79),(79,80),(82,85),(86,87),(87,88),(91,92)]:
            self.assertLess(dist(yellow(end(i)),yellow(m.pose(j,0))),1.e-6)

    def test_occupied_then_free(self):
        for i in (5,6,80,81,82,89,90):
            self.assertEqual(end(i)['stats'][:2],[0,0])
        self.assertEqual(end(85)['stats'][:2],[1,0])
        self.assertEqual(end(86)['stats'][:2],[1,6])
        self.assertEqual(end(87)['stats'][2:],list(sim.BERTHS[0]))
        self.assertEqual(end(92)['stats'],end(87)['stats'])
        self.assertEqual(yellow(m.pose(87,10)),(3.,6.))

    def test_wings_at_dock(self):
        lifts=[]
        for t in range(m.TICKS[88]+1):
            frame=m.pose(88,t)
            self.assertEqual(yellow(frame),sim.BERTHS[0])
            lifts.extend(x[4]for x in props(frame)if x[8]==5)
        self.assertGreater(max(lifts),.99)
        self.assertLess(lifts[-1],.001)
