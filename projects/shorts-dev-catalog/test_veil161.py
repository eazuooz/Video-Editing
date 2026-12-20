import json
import unittest
from veil161 import cut, frame, probe, mask, report


class Bookshop(unittest.TestCase):
    def test_measure(self):
        self.assertEqual([mask(x) for x in (0,60,120,240,360)], [0,.25,.5,1,1])
        self.assertTrue(cut(.49,.5,4,6))
        self.assertFalse(cut(.5,.5,4,6))
        self.assertFalse(cut(0,.5,6,6))

    def test_no_hole_in_back(self):
        fixed=frame('cut',60)
        self.assertEqual(probe(fixed,650,540,False)['result'],'far')
        self.assertEqual(probe(frame('bothShelves',60),650,540,False)['result'],'floor')
        self.assertFalse(probe(fixed,540,540,True)['farRemoved'])

    def test_threshold(self):
        for k in (0,.25,.5,.75,1):
            f=frame('cut',60,k)
            visible=[x for x in range(1080) if probe(f,x+.5,540,False)['nearRemoved']]
            self.assertEqual(len(visible),int(k*480))

    def test_no_change_when_closer(self):
        self.assertEqual(probe(frame('front',60),540,540,True)['result'],'reader')
        self.assertFalse(probe(frame('front',60),540,540,False)['nearRemoved'])

    def test_only_the_body_is_highlighted(self):
        f=frame('silhouette',60)
        self.assertEqual(probe(f,540,540,True)['result'],'silhouette')
        self.assertEqual(probe(f,540,540,False)['result'],'near')

    def test_follow(self):
        for tick in range(121):
            f=frame('cut',tick)
            self.assertEqual(probe(f,*f['reader'][:2],True)['result'],'reader')
        self.assertEqual(probe(frame('fixed',120),780,540,True)['result'],'near')

    def test_bad_inputs(self):
        for args in [('cut',121),('cut',0,-1),('cut',3.1),('game',3)]:
            with self.assertRaises(ValueError):
                frame(*args)
        with self.assertRaises(ValueError):
            mask(float('nan'))
        self.assertEqual(report(),json.loads(json.dumps(report())))
