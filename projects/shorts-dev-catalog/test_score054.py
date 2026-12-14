import unittest
from score054 import expected, pose, TICKS, GAME, testposes, VIEWS

def rgb(i,idx=0,k=None):
    return expected(pose(i,TICKS[i] if k is None else k))[idx]

class Lanterns(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual([rgb(i) for i in [3,4,5]],[[1,0,0],[1,1,0],[1,1,1]])
        self.assertEqual([rgb(i) for i in [29,31,32]],[[1,1,1],[0,1,1],[0,0,0]])
        self.assertEqual(rgb(32,k=50),[0,0,1])

    def test_saturation(self):
        self.assertEqual(rgb(9),[.2,.3,.4])
        for got in rgb(10):
            self.assertAlmostEqual(got,.6)
        self.assertAlmostEqual(rgb(16,0)[0]-.2,.4)
        self.assertEqual(rgb(16,1),[1.]*3)
        self.assertAlmostEqual(rgb(16,1)[0]-.9,.1)
        self.assertEqual(rgb(23,1),[.65]*3)

    def test_rim_changes_neither_center(self):
        self.assertNotEqual(pose(27,0)['panels'][1]['rim'],pose(27,TICKS[27])['panels'][1]['rim'])
        for k in range(TICKS[27]+1):
            self.assertEqual(rgb(27,1,k),rgb(27,0,k))
            self.assertEqual(rgb(27,1,k),[1]*3)

    def test_shadow_and_screen(self):
        self.assertEqual(rgb(41),[.45]*3)
        self.assertEqual(rgb(41,1),[.1]*3)
        self.assertEqual(rgb(47),[1]*3)
        self.assertAlmostEqual(rgb(47,1)[0],.94)

    def test_alpha_moves_through_both_endpoints(self):
        self.assertEqual(rgb(50,k=0),[.9]*3)
        self.assertEqual(rgb(50),[.4]*3)
        self.assertEqual(rgb(51),[.65]*3)

    def test_schedule(self):
        self.assertEqual(GAME,{1,2,13,14,15,24,25,37,38,39,40,52,53})
        self.assertEqual(set(VIEWS.values()),set(range(1,12)))
        keys={(p['id'],p['tick'])for p in testposes()}
        for i,d in TICKS.items():
            self.assertTrue({(i,0),(i,d)}<=keys)
            for tick in range(d+1):
                samples=expected(pose(i,tick))
                self.assertTrue(1<=len(samples)<=2)
                self.assertTrue(all(0<=v<=1 for x in samples for v in x))
            with self.assertRaises(ValueError):
                pose(i,d+1)
