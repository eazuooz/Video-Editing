from unittest import TestCase
from paper079 import COUNT,ORDER,TURN,step,slot,address,values,point

class TestPaperPositions(TestCase):
    def test_wrap_and_quarters(self):
        for k,v in enumerate([0,1,0,-1]):
            for x in values(k*TURN//4):self.assertAlmostEqual(x,v,places=6)
        self.assertEqual([slot(i) for i in [0,255,256,TURN-1]],[0,0,1,1023])
        for i in [-1,TURN]:
            with self.assertRaises(ValueError):values(i)

    def test_shared_and_copied_values(self):
        self.assertEqual(sorted(ORDER),list(range(COUNT)))
        for i in range(COUNT):
            a=address(i,63,False)
            b=address(i,63,True)
            self.assertEqual(b%4096,a)
            self.assertEqual(a%4,0)
            self.assertLess(b,10137600)

    def test_measured_endpoints(self):
        self.assertEqual(step(325,39),131071)
        a=point(325,39)
        b=point(2372,54)
        self.assertAlmostEqual(abs(a['x'][0]-a['expected']),.73342995)
        self.assertAlmostEqual(abs(b['x'][2]-b['expected']),6.72115444)
        for i,t in [(-1,0),(COUNT,0),(0,-1),(0,64)]:
            with self.assertRaises(ValueError):point(i,t)
