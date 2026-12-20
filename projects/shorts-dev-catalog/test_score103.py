import unittest
from series import read, P, sha
from score103 import scene, pose, VIEWS, pilot


class ShotClock(unittest.TestCase):
    def test_inputs(self):
        p=P/'drafts/103-pilot.json'
        self.assertEqual(sha(p),'aba0ddee5ad9d116574f74c911f0898e5a8dc64e293d801ef9fef0a8ce0253fa')
        self.assertEqual({r['id']:int(r['shot'][1:]) for r in read(p)['lines'] if r['shot'].startswith('D')}, VIEWS)
        for row in [(1,0),(2,10),(55,30),(12,-1),(5,61),(5,0.8)]:
            with self.assertRaises(ValueError):
                pose(*row)

    def test_height(self):
        self.assertEqual([pose(i,0)['height'] for i in (39,41,43,44,50,51)],[2,2,24,24,75,75])
        self.assertTrue(all(pose(i,60)['height']==pose(i+1,0)['height'] for i in range(41,51)))
        r=[pose(i,t)['height'] for i in range(39,51) for t in range(61)]
        self.assertEqual(sorted(r),r)

    def test_cumulative_pixel(self):
        swatches=[scene(pose(i,60))['sky']['rgb'] for i in range(27,31)]
        self.assertEqual(swatches,[[13,26,44],[71,107,150],[96,139,185],[97,141,187]])
        self.assertEqual({r['count'] for r in pilot() if r['view']==4},set(range(33)))
        self.assertEqual(scene(pose(31,60))['sky']['rgbB'],swatches[-1])

    def test_same_markers(self):
        eyes=[scene(row)['sky'] for row in pilot()]
        self.assertEqual(len(eyes),193)
        self.assertEqual({tuple(d['pixelA']) for d in eyes},{(540.5,164.5)})
        self.assertEqual({tuple(d['pixelB']) for d in eyes},{(540.5,444.5)})
        for d in eyes:
            self.assertFalse(d['hitA'])
            self.assertTrue(d['hitC'])
            if d['height']==75:
                self.assertFalse(d['hitB'])
                self.assertEqual(d['rgbA'],[0,0,0])


if __name__=='__main__':
    unittest.main()
