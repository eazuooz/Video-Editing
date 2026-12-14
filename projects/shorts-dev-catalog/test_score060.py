from unittest import TestCase
from score060 import *


class Show(TestCase):
    def result(self,i):
        return pose(i,TICKS[i])

    def test_slots(self):
        self.assertEqual(GAME,{1,2,8,9,23,24,38,39,51,52,64,65})
        self.assertEqual([self.result(i)['counters'] for i in (11,12,14,15,16)],[1,2,4,8,3])
        self.assertEqual(self.result(20)['prize'],4)
        self.assertEqual(self.result(22)['prize'],4)
        self.assertEqual(self.result(30)['high'][0],2)
        self.assertEqual(self.result(30)['low'][0],4)

    def test_shifts(self):
        self.assertEqual(self.result(43)['slot'],4)
        self.assertEqual(self.result(43)['prize'],0)
        self.assertEqual(self.result(45)['prize'],3)
        self.assertEqual(self.result(48)['slot'],2)
        self.assertEqual(self.result(48)['prize'],0)
        self.assertEqual(self.result(50)['prize'],4)
        self.assertEqual(self.result(56)['prize'],1)
        self.assertEqual(self.result(56)['slot'],4)
        self.assertEqual(self.result(61)['prize'],3)

    def test_full_sequence(self):
        samples={(r['id'],r['tick']) for r in testposes()}
        for i,ticks in TICKS.items():
            self.assertIn((i,0),samples)
            self.assertIn((i,ticks),samples)
            for j in range(ticks+1):
                r=pose(i,j)
                self.assertEqual(r['high'],[2,4,3,1])
                self.assertTrue(r['prize'] in range(5))
                self.assertTrue(r['slot'] in range(5))
            with self.assertRaises(ValueError):
                pose(i,ticks+1)
