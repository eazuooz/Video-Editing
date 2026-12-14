import unittest
from score059 import *


class ShotTests(unittest.TestCase):
    def test_index(self):
        self.assertEqual(set(range(1,65))-GAME,set(VIEWS))
        self.assertEqual(GAME,{1,2,9,10,17,18,33,34,50,51,63,64})
        self.assertEqual(len(ENDS),9)
        self.assertEqual(set(VIEWS),{p['id'] for p in testposes()})

    def test_count(self):
        for i,key,want in [(20,'ore',3),(21,'apples',5),(30,'apples',5),(56,'apples',2),(60,'apples',5)]:
            values=[pose(i,x)[key] for x in range(TICKS[i]+1)]
            self.assertEqual(sorted(values),values)
            self.assertEqual(set(values),set(range(want+1)))

    def test_paper(self):
        self.assertEqual([pose(i,TICKS[i])['count'] for i in (22,23,24,35,36,37,38,39,40,41,42)],
                         [0,1,2,2,3,3,3,4,4,3,4])
        self.assertEqual(pose(40,0)['total'],10)
        self.assertEqual(pose(40,0)['digits'],[2,7,1,0])
        self.assertEqual(pose(44,0)['digits'],[2,5,2,9])

    def test_pier(self):
        for i,number,fruits in [(25,2,5),(32,2,5),(45,2,5),(57,5,2),(62,2,5)]:
            r=pose(i,TICKS[i])
            self.assertEqual((r['island'],r['apples'],r['ore']),(number,fruits,3 if i==25 else 0))

    def test_copy(self):
        self.assertEqual(pose(46,0)['valid'],1)
        for i in range(47,50):
            r=pose(i,0)
            self.assertEqual((r['digits'],r['total'],r['valid'],r['apples'],r['island']),([2,6,1,8],9,0,0,0))

    def test_swap(self):
        for r in testposes():
            if r['view']==8:self.assertEqual((r['total'],r['valid']),(8,1))
        self.assertEqual(pose(52,0)['digits'],[2,5,1,8])
        self.assertEqual(pose(52,TICKS[52])['digits'],[5,2,1,8])

    def test_invalid_sample(self):
        for tick in [-1,49,1.5]:
            with self.assertRaises(ValueError):pose(19,tick)
