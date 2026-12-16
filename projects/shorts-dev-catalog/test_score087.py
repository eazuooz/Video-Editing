import unittest
import score087 as s
from corner087 import experiment,Photo

class CameraFrames(unittest.TestCase):
    def end(self,i):
        return s.pose(i,s.TICKS[i])

    def test_game_separate(self):
        self.assertEqual(sorted(set(range(1,86))-set(s.TICKS)),[1,11,33,46,56,78])
        self.assertEqual(len(s.SCENES),37)
        self.assertEqual(len(list(s.testposes())),395)

    def test_monotone_motion_and_coverage(self):
        for i,last in s.TICKS.items():
            seq=[s.pose(i,t) for t in range(last+1)]
            for field in ('step','record'):
                values=[p[field] for p in seq]
                self.assertIn(values,[sorted(values),sorted(values,reverse=True)])
                self.assertTrue(all(abs(a-b)<=1 for a,b in zip(values,values[1:])))
            for p in seq:
                self.assertTrue(all(65<x<1015 and 200<y<976 for x,y in s.projections(p)))
                if 5<=p['view']<=6:
                    self.assertEqual(p['a'],p['b'])
                if p['server']:
                    self.assertEqual(p['b'],10)
                    self.assertEqual(p['a']+2,p['record'])
        for t in [-1,True,None,37]:
            with self.assertRaises(ValueError):s.pose(2,t)

    def test_out_and_back(self):
        for i,L,R in [(8,1,0),(10,1,0),(15,1,1),(28,1,0),(29,1,1),(48,1,1),
                      (50,0,1),(53,0,1),(55,0,1),(85,0,1)]:
            v=self.end(i)
            self.assertEqual((v['visibleA'],v['visibleB']),(L,R))
        for i in (40,45,42):
            final=self.end(i)
            self.assertTrue(final['visibleB'])
            self.assertEqual(final['b'],0)
        self.assertEqual([self.end(i)['step'] for i in (40,45,42)],[4,6,9])

    def test_same_image(self):
        for i in (55,57,58,59,65,66,69,74,76,80,83,85):
            self.assertEqual(self.end(i)['b'],10)
        for i in (69,71,77,81,83):
            p=self.end(i)
            photo=(s.SHORT if i==81 else s.DEFAULT).photo(p['shutter'],p['limit'])
            self.assertEqual((p['record'],p['visibleA'],p['step']),
                             (photo['read'],photo['accepted'],photo['arrival']))
        self.assertEqual(self.end(81)['age'],3)
        self.assertEqual(self.end(83)['age'],7)

    def test_magnification_and_clearance(self):
        for p in s.testposes():
            self.assertTrue(470<=p['focal']<=625)
            if p['frozen'] or p['server']:
                self.assertEqual(p['focal'],625)
            # The robot and aerial fit on the map, even at the two extremes.
            self.assertLess((abs(p['xa'])+.745)*s.MAP_SCALE,198)
            for ax in (p['xa'],p['xb']):
                self.assertLess((abs(ax)+.61)*p['focal']/6,264)
