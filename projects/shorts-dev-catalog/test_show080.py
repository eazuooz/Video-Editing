import unittest
from show080 import height,lookup,COARSE,FINE,errors,bake


class ShowTests(unittest.TestCase):
    def test_missing_moment(self):
        self.assertEqual(lookup(COARSE,1.5),(1,.5,1.,2.))
        self.assertEqual(height(1.5),2.25)
        self.assertEqual(lookup(FINE,1.5)[3],2.25)

    def test_joins(self):
        for table in [COARSE,FINE]:
            for t,h in table:
                self.assertEqual(lookup(table,t)[2:],(h,h))

    def test_clock(self):
        for t in [-.01,4.001,float("nan")]:
            self.assertRaises(ValueError,height,t)
            self.assertRaises(ValueError,lookup,FINE,t)
        for count in [0,-1,13,1.0]:
            self.assertRaises(ValueError,bake,count)
        self.assertRaises(ValueError,lookup,COARSE[::-1],.25)

    def test_independent_polynomial(self):
        for j in range(241):
            t=j/60
            u=min(t,4-t)
            expected=u*u if u<=1 else 1+2*(u-1)+2*(u-1)**2-2*(u-1)**3
            self.assertAlmostEqual(height(t),expected)
            self.assertTrue(0<=height(t)<=3)

    def test_errors(self):
        self.assertAlmostEqual(errors(COARSE)[1][1],8/27)
        self.assertAlmostEqual(errors(FINE)[1][1],.050814814814815)
        self.assertLess(errors(FINE)[1][1],errors(COARSE)[1][1])

    def test_uneven(self):
        self.assertEqual(lookup(((0,0),(.5,1),(3.5,5),(4,0)),1.25),(1,.25,1,2.))
