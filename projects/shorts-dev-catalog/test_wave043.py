import unittest
from wave043 import measurements,sample,dist,anchors,pose
from score043 import testposes as samples

class Waves(unittest.TestCase):
    def test_superposition(self):
        self.assertEqual(measurements()['rise'],[1,1.5,1.5,.5,.5])
    def test_narrower_not_taller(self):
        m=measurements()
        self.assertLess(m['dotsAfter'],m['dotsBefore'])
        self.assertEqual(sample(19)[1],sample(22)[1])
    def test_orbit_returns(self):
        a,b,c,d,e=measurements()['orbit']
        self.assertAlmostEqual(dist(a,e),0)
        self.assertTrue(a[1]<b[1]<c[1] and d[0]<a[0]<b[0])
    def test_camera_and_boundary(self):
        self.assertEqual(sample(26),sample(27,0))
        self.assertEqual(sample(32),sample(33,0))
        self.assertTrue(all(160<x<920 for r in samples() for x in anchors(r)))
        with self.assertRaises(ValueError):pose(35,0)
if __name__=='__main__':unittest.main()
