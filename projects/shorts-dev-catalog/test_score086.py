from score086 import *
import unittest

def end(i):
    return pose(i,TICKS[i])

class Directions(unittest.TestCase):
    def test_marked_points(self):
        self.assertEqual(len(VIEWS),69)
        for i,n in TICKS.items():
            for t in range(n+1):
                state=pose(i,t)
                self.assertEqual(state['id'],i)
                self.assertTrue(state['marks'])
                for j in range(0,len(state['marks']),3):
                    x,y=project(state,state['marks'][j:j+3])
                    self.assertTrue(65<x<1015 and 130<y<925)

    def test_expansion(self):
        self.assertEqual([end(i)['step']for i in (11,12,13,14,15)],[1,5,13,54,109])
        self.assertEqual(DIRECTIONS[START],15)
        self.assertEqual(DIRECTIONS[PATH[1]],14)
        self.assertEqual(len(end(21)['arrows']),108*6)
        self.assertEqual(len(REMAIN),54)
        self.assertNotIn(START,REMAIN)
        self.assertTrue(end(62)['closed'])

    def test_first_step(self):
        self.assertGreater(end(22)['nearest'],pose(22,0)['nearest'])
        self.assertEqual(end(24)['carts'][:2],[5,1])
        self.assertEqual(end(26)['carts'][:2],list(GOAL))
        self.assertEqual(end(57)['carts'][:2],list(SHIFT))
        self.assertEqual(end(59)['carts'][:2],list(GOAL))

    def test_visits(self):
        self.assertEqual(end(35)['step'],1940)
        self.assertEqual(end(37)['step'],109)
        for i in (40,75):self.assertEqual(end(i)['checks'],330)
        self.assertEqual(end(68)['step'],2)
        self.assertEqual(end(70)['step'],109)

    def test_one_cart_waits(self):
        before,after=pose(52,0)['carts'],end(53)['carts']
        self.assertEqual(after[0:2],[5,4])
        self.assertNotEqual(before[3],after[3])
        self.assertEqual(before[6:],after[6:])
        carts=end(55)['carts']
        self.assertTrue(any(carts[j:j+2]==[5,4] and carts[j+4]==GOLD for j in range(0,len(carts),6)))

    def test_separate_timings(self):
        self.assertAlmostEqual(end(47)['nearest'],1.11/.247)
        self.assertAlmostEqual(end(49)['nearest'],.561/.008)
        self.assertEqual(len(end(47)['bars']),12)
