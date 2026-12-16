import unittest
from score093 import *

class TestStage(unittest.TestCase):
    def final(self,i):
        return pose(i,TICKS[i])

    def test_length_does_not_score(self):
        long,short=map(self.final,(5,7))
        self.assertEqual((long['step'],short['step']),(250,250))
        self.assertEqual((len(long['trail']),len(short['trail'])),(41,9))
        self.assertEqual((long['count'],short['count']),(1,1))
        self.assertLess(long['trail'][0],0)
        self.assertGreater(short['trail'][0],0)
        fast=self.final(24)
        self.assertAlmostEqual(fast['alt']+3,2*(fast['x']+3))

    def test_interval(self):
        self.assertEqual({pose(31,t)['step'] for t in range(TICKS[31]+1)}|{self.final(32)['step']},{100,200})
        self.assertEqual([self.final(i)['count']for i in (29,30,38,40,42,43)],[0,0,0,1,1,1])
        self.assertEqual([self.final(i)['step']for i in (35,36,38,40,42,43)],[100,200,150,200,150,200])

    def test_press(self):
        self.assertEqual([self.final(i)['count']for i in (48,49,51,55,62,64)],[0,0,1,1,1,0])
        self.assertEqual((self.final(59)['common'],self.final(59)['offset']),(210,60))
        self.assertEqual([self.final(i)['confirmed']for i in (51,55,62,64)],[1,1,0,0])
        self.assertEqual([self.final(i)['limit']for i in (48,51,62)],[20,40,40])
        self.assertTrue(all(self.final(i)['press']==180 for i in range(45,65)))
        self.assertEqual(self.final(67)['count'],1)

    def test_all_poses(self):
        self.assertEqual(len(VIEWS),61)
        self.assertEqual(set(range(1,68))-VIEWS.keys(),{1,10,26,33,44,65})
        for i,n in TICKS.items():
            for j in range(n+1):
                s=pose(i,j)
                self.assertEqual(s['x'],s['trail'][-1])
                for k,cam in enumerate((s['above'],s['below'])):
                    for p in markers(s,k):
                        x,y=project(cam,p,k)
                        self.assertTrue(16<x<1064 and 22<y-540*k<518,(i,j,x,y))
        self.assertEqual(len(list(testposes())),305)
