from unittest import TestCase
from score094 import *


def last(i):
    return pose(i,TICKS[i])


class KitchenTest(TestCase):
    def test_projection(self):
        self.assertEqual(set(VIEWS),set(range(1,65))-{1,23,29,34,55,62})
        for s in testposes():
            for j,cam in enumerate([s['above'],s['below']]):
                for p in markers(s,j):
                    x,y=project(cam,p,j)
                    self.assertTrue(68<x<1012 and 68<y-540*j<472,(s['id'],j,p))

    def test_slot_follows_only_when_attached(self):
        self.assertEqual(last(14)['turn'],last(17)['turn'])
        self.assertEqual(last(14)['spot'],[1,0])
        self.assertAlmostEqual(last(17)['spot'][0],2)
        self.assertAlmostEqual(last(17)['spot'][1],1)
        for s in testposes():
            if s['view']==10:
                x,z=s['spot']
                self.assertAlmostEqual((x-1)**2+(z-1)**2,1)

    def test_hand_and_door(self):
        self.assertEqual(last(20)['yaw'],0)
        self.assertEqual(last(22)['door'],1)
        self.assertEqual(last(26)['door'],0)
        self.assertEqual(last(25)['food'],0)
        self.assertEqual(last(27)['food'],1)
        self.assertNotEqual(last(25)['hand'],last(25)['bread'])
        for i in (27,28,31,32,33,35,36,37):
            self.assertEqual(last(i)['hand'],last(i)['bread'])
        self.assertNotEqual(last(36)['bread'],last(37)['bread'])
        self.assertEqual(last(38)['food'],0)
        self.assertEqual(last(38)['bread'],last(37)['bread'])
        self.assertNotEqual(last(38)['hand'],last(38)['bread'])

    def test_block_no_reward(self):
        self.assertEqual(last(41)['sit'],1)
        self.assertEqual(last(41)['energy'],0)
        self.assertEqual(last(42)['energy'],2)
        self.assertTrue(last(51)['blocked'])
        self.assertFalse(last(52)['blocked'])
        self.assertEqual(last(51)['sit'],0)
        self.assertEqual(last(51)['energy'],0)
        self.assertEqual(last(53)['sit'],1)
        self.assertEqual(last(53)['energy'],0)
        self.assertEqual(last(54)['energy'],2)
