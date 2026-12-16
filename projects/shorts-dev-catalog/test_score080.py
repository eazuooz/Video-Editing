import unittest
from struct import pack,unpack
from score080 import SCENES,TICKS,pose,VIEWS
from show080 import lookup,COARSE,FINE

class TestShowScore(unittest.TestCase):
    def test_clock_single_precision(self):
        for i,end in TICKS.items():
            for tick in range(end+1):
                s=pose(i,tick)
                clock=unpack('<f',pack('<f',s['clock']))[0]
                k,u,h,l=lookup(FINE if s['quantity']==16 else COARSE,clock)
                self.assertEqual(s['step'],k)
                for x,y in zip([h,l,k,u],s['stats'][2:6]):
                    self.assertAlmostEqual(x,y,delta=2e-5)
    def test_match_and_fix(self):
        self.assertEqual(len(SCENES),25)
        self.assertEqual(len(VIEWS),85)
        for i,w,h in [(5,2,1),(40,2,1),(87,2.25,2.25)]:
            s=pose(i,TICKS[i])
            self.assertEqual(s['marks'][:6],[0,w,0,.43,h,0])
            self.assertEqual(s['clock'],1.5)
    def test_edge(self):
        for i in [91,92,93]:
            for tick in range(TICKS[i]+1):
                s=pose(i,tick)
                self.assertEqual(bool(s['flags']&4),s['clock']==4)
        self.assertTrue(pose(93,0)['flags']&4)
    def test_no_game_replacement(self):
        with self.assertRaises(ValueError):pose(1,0)
        with self.assertRaises(ValueError):pose(97,TICKS[97]+1)
