import unittest
import reeds116 as reeds

class Wind(unittest.TestCase):
    def test_fixed_roots(self):
        for time in range(241):
            for mode in ('uniform','independent','wind'):
                stem=reeds.stem(3,2,time/60,mode=mode)
                self.assertEqual(stem[0],(3,0,2))
                self.assertAlmostEqual(stem[2][0]-3,(stem[4][0]-3)/4)
                self.assertTrue(3<=stem[4][0]<=3.4)

    def test_lag(self):
        for speed,delay in [(2,1),(4,.5),(-2,-1)]:
            for j in range(160):
                for z in (0,3,7):
                    self.assertAlmostEqual(reeds.texture(0,z,j/60,speed),reeds.texture(2,z,j/60+delay,speed))
        self.assertEqual(reeds.report()['crest'],[[.4,.2,0],[.2,.4,.2],[0,.2,.4]])

    def test_counterexample(self):
        for j in range(120):
            dx=[reeds.stem(i,0,j/60,mode='uniform')[-1][0]-i for i in range(8)]
            self.assertAlmostEqual(min(dx),max(dx))
        self.assertNotAlmostEqual(reeds.stem(2,0,1,mode='independent')[-1][0],2.4)

    def test_mesh(self):
        self.assertEqual(reeds.layouts(),[dict(groups=4,blades=256,triangles=2048),
            dict(groups=4,blades=256,triangles=1280),dict(groups=3,blades=192,triangles=1152)])
        for n in (0,3,8):
            with self.assertRaises(ValueError):reeds.stem(0,0,0,n)

    def test_lod(self):
        for x in range(8):
            near=reeds.stem(x,3,.125)
            far=reeds.stem(x,3,.125,segments=1)
            self.assertEqual([near[0],near[-1]],far)
        for i in range(-300,300):
            self.assertTrue(0<=reeds.texel(i,3)<=1)
            self.assertAlmostEqual(reeds.texel(i,3),reeds.texel(i+256,3))
if __name__=='__main__':unittest.main()
