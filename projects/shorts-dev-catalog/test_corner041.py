import unittest
from corner041 import Body,advance,compare,wall_jump,lift_extra

class Corner(unittest.TestCase):
    def test_clearance(self):
        self.assertEqual(compare()['direct'],[[0,0]])
        self.assertEqual(compare()['corner'],[[0,0],[-1,0],[-1,1]])
        self.assertEqual(compare()['deep'],[[0,0]])
        self.assertEqual(compare()['sideBlocked'],[[0,0]])
    def test_dash(self):
        self.assertEqual(compare()['dash'],[[0,0],[0,1],[1,1]])
        self.assertEqual(compare()['headBlocked'],[[0,0]])
    def test_no_snap(self):
        self.assertEqual(advance(Body(0,0),(0,1),[Body(3,4)]),[Body(0,0),Body(0,1)])
    def test_mirror(self):
        self.assertEqual(advance(Body(0,0),(0,1),[Body(-2,4)])[-1],Body(1,1))
    def test_invalid(self):
        with self.assertRaises(ValueError):advance(Body(0,0),(1,0),[Body(2,3)])
    def test_distance_and_time_are_separate(self):
        self.assertEqual([wall_jump(n) for n in [-1,0,1,2]],[False,True,True,False])
        self.assertEqual([lift_extra(n) for n in [-1,0,2,3]],[False,True,True,False])
