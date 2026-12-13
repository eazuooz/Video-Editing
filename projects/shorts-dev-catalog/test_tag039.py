"""Validate the clocks before building Unity panels. No online service required."""
import unittest
from score039 import pose, scene, path, testposes, decision, behind_wall

class BellDemo(unittest.TestCase):
    def test_every_view_and_inputs(self):
        self.assertEqual({row['id'] for row in testposes()},set(range(1,36))-{1,2,6,27,34})
        for i,tick in [(0,0),(36,0),(1,0),(3,-1),(8,101),(10,2.5)]:
            with self.assertRaises(ValueError):pose(i,tick)

    def test_same_instant_then_delays(self):
        for tick in range(101):
            r=pose(10,tick)
            self.assertEqual(r['runnerMs'],r['serverMs'])
            self.assertEqual(r['taggerMs'],r['serverMs'])
            self.assertEqual(pose(13,tick)['runnerMs'],150)
        for i in (13,14,15,16):
            s=pose(i,100)
            self.assertEqual([path(s[key+'Ms'],False)[0] for key in ('runner','server','tagger')],[600,400,0])

    def test_replay_keeps_the_input(self):
        for t in range(101):
            p,q=pose(18,t),pose(22,t)
            for key in ['serverMs','runnerMs','taggerMs','pressMs','arrivalMs']:
                self.assertEqual(p[key],q[key])
            self.assertEqual(p['taggerMs'],0)
            self.assertEqual(p['result'],-1)
        self.assertEqual(pose(20,0)['result'],0)
        self.assertEqual(pose(24,0)['result'],1)
        for t in range(1,101):
            self.assertGreater(pose(26,t)['runnerMs'],pose(26,t-1)['runnerMs'])
            self.assertEqual(pose(26,t)['historyMs'],0)

    def test_turn_and_late_press(self):
        self.assertFalse(behind_wall(170))
        self.assertTrue(behind_wall(171))
        at_press=pose(29,0)
        self.assertFalse(at_press['occluded'])
        self.assertTrue(pose(29,21)['occluded'])
        self.assertEqual(pose(29,99)['result'],-1)
        self.assertEqual(pose(29,100)['result'],1)
        self.assertFalse(pose(32,66)['pressed'])
        self.assertTrue(pose(32,67)['pressed'])
        late=pose(33,100)
        self.assertEqual(path(late['historyMs'],True),(400,0))
        self.assertEqual(late['result'],0)

    def test_boundary_and_expiry(self):
        self.assertTrue(decision(origin_ms=75)['fromHistory'])
        self.assertFalse(decision(origin_ms=76)['fromHistory'])
        self.assertTrue(decision(retention_ms=150)['fromHistory'])
        self.assertIsNone(decision(retention_ms=149)['fromHistory'])
