import unittest
from pulse093 import *

class StageTiming(unittest.TestCase):
    def test_skip(self):
        d = study()
        self.assertEqual(d['locations'][1:3],[-1000,1000])
        self.assertEqual(d['sampled'],[])
        self.assertEqual(d['crossed'],[2])
        self.assertEqual(hits([0,150,150,300]),[1])
        with self.assertRaises(ValueError):
            hits([170,149])

    def test_streak(self):
        short, long = (sparks(250,d) for d in (40,200))
        self.assertEqual(short[-1],long[-1])
        self.assertTrue(short[0] > 0 and 0 in long)
        self.assertEqual(sparks(250,0),[2000])
        self.assertEqual(sparks(0,200),[-3000])
        with self.assertRaises(ValueError):
            sparks(0,-1)

    def test_clock(self):
        self.assertEqual([w['score'] for w in study()['windows']], [0,1,0,1])
        self.assertEqual(KeyPress(180,30).offset,60)
        for sign in (-1,1):
            self.assertTrue(KeyPress(150+sign*40).accepted)
            self.assertFalse(KeyPress(150+sign*41).accepted)
        with self.assertRaises(ValueError):
            KeyPress(150,0,-2)

    def test_independent_of_draw_rate(self):
        for step in (1, 9, 17, 30, 75, 100, 151, 200):
            stamps = list(range(0,420,step))
            self.assertEqual(len(hits(stamps)),1)
            for t in stamps:
                self.assertEqual(sparks(t,40)[-1],sparks(t,200)[-1])
