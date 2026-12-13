from score042 import *
import unittest

class Timing(unittest.TestCase):
    def test_all_pilot_positions(self):
        rows=list(testposes())
        self.assertEqual(len({r['id']for r in rows}),37)
        for i in {r['id']for r in rows}:
            for t in range(span(i)[1]+1):
                p=pose(i,t)
                for row in '01':
                    self.assertTrue(0<=p['x'+row]<=50000)
                    self.assertTrue(0<=p['y'+row]<=10000)
                    if p['x'+row]>40000 and p['y'+row]>0:
                        self.assertIn(i,range(24,31))
    def test_replay(self):
        self.assertEqual(stage(26,1)[2:4],true(2))
        for i in (27,28,29):
            self.assertEqual(stage(i,0)[2:4],true(i-25))
            self.assertEqual(stage(i,1)[2:4],true(i-24))
        self.assertEqual(stage(29,1)[:4],(5,1,3,1))
    def test_display(self):
        self.assertEqual(stage(34,.49)[2:4],(5,0))
        self.assertEqual(stage(34,.5)[2:4],(3,1))
        self.assertEqual(stage(13,.6)[-1],0)
        self.assertEqual(stage(16,.3)[-1],1)
    def test_mixed(self):
        self.assertEqual(stage(38,1)[:4],(5,0,3,0))
        self.assertEqual(stage(39,1)[:4],(3,1,3,1))
        self.assertEqual(stage(40,.5)[2:4],(4,1))
        self.assertEqual(stage(40,1)[2:4],(3,1))
