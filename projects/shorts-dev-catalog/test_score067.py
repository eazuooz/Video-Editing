import unittest
from score067 import *

class Views(unittest.TestCase):
    def test_all(self):
        for i,last in TICKS.items():
            for j in range(last+1):
                p=pose(i,j)
                self.assertEqual(p['view'],VIEWS[i])
                self.assertTrue(0<=p['firefly'][0]<=8)
                if p['method']=='follow':
                    self.assertAlmostEqual(p['firefly'][1]-p['ground'],.75)
    def test_cliff(self):
        before=pose(47,60)
        after=pose(48,60)
        self.assertAlmostEqual(before['firefly'][1]-after['firefly'][1],2)
    def test_only_view_changes(self):
        states=[pose(i,j) for i in [54,55]for j in range(61)]
        self.assertEqual(len(set(tuple(s['firefly']) for s in states)),1)
        self.assertEqual(max(s['pitch'] for s in states),90)
        self.assertTrue(all(s['guide']=='level' for s in states))
    def test_click(self):
        self.assertEqual(pose(27,60)['click'],2)
        self.assertEqual(pose(30,60)['click'],8)
        self.assertGreater(pose(29,60)['ground'],pose(29,60)['firefly'][1])
        self.assertEqual(pose(30,60)['firefly'][1],pose(30,60)['flower'])

if __name__=='__main__':unittest.main()
