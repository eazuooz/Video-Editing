import unittest
from cake074 import *

class CakeGeometry(unittest.TestCase):
    def test_profile(self):
        self.assertAlmostEqual(area(STAR),.785)
        self.assertEqual(len(set(STAR)),10)
        for a,b in pairs(list(range(10))):
            for u,v in pairs(list(range(10))):
                if len({a,b,u,v})<4:continue
                def interval(i,j,axis):
                    return sorted((STAR[i][axis],STAR[j][axis]))
                def separate(axis):
                    lo,hi=interval(a,b,axis)
                    start,end=interval(u,v,axis)
                    return hi<start or end<lo
                if separate(0) or separate(1):continue
                def signs(i,j,k,l):
                    return orient(STAR[i],STAR[j],STAR[k])*orient(STAR[i],STAR[j],STAR[l])
                self.assertFalse(signs(a,b,u,v)<=0 and signs(u,v,a,b)<=0)
    def test_blocker(self):
        tris,failed=ears(STAR)
        self.assertEqual(failed[0],((9,0,1),[5]))
        self.assertEqual(tris[0],(1,2,3))
        self.assertNotIn((9,0,1),tris)
        self.assertEqual(len(tris),8)
        self.assertAlmostEqual(sum(area([STAR[k]for k in t])for t in tris),area(STAR))
    def test_general_loop(self):
        self.assertRaises(ValueError,ears,STAR[::-1])
        self.assertRaises(ValueError,ears,[(0,0),(1,1),(2,2)])
        self.assertEqual(len(ears([(0,0),(1,0),(1,1),(0,1)])[0]),2)
    def test_fraction(self):
        a={'normal':(1,0,0),'uv':(0,.1),'position':(1,0,-.4)}
        b={'normal':(0,1,0),'uv':(1,.9),'position':(3,0,1.2)}
        s=corner(a,b,-1,3)
        self.assertAlmostEqual(s['uv'][0],.25)
        self.assertAlmostEqual(s['uv'][1],.3)
        self.assertAlmostEqual(s['position'][0],1.5)
        self.assertAlmostEqual(s['position'][2],0)
        self.assertAlmostEqual(sum(x*x for x in s['normal']),1)
        self.assertAlmostEqual(s['normal'][0]/s['normal'][1],3)
        self.assertEqual(s['t'],1-corner(b,a,3,-1)['t'])
        self.assertRaises(ValueError,corner,a,b,1,3)
        self.assertRaises(ValueError,corner,a,b,0,3)
        self.assertRaises(ValueError,corner,a,dict(b,normal=(-1,0,0)),-1,1)
    def test_shared_diagonals(self):
        s=slice_at()
        self.assertEqual((len(s['points']),len(s['rim']),len(s['cap'])),(40,10,18))
        self.assertEqual({v for t in s['cap'] for v in t},set(range(20,40)))
        self.assertTrue(all(abs(p[2])<1.e-12 for p in s['points'][20:]))
        self.assertTrue(all(area([s['points'][v] for v in tri])>EPS for tri in s['cap']))
        self.assertAlmostEqual(sum(area([s['points'][v]for v in t]) for t in s['cap']),area(STAR))
        for side in [1,-1]:
            self.assertEqual(len(exposed(s['openSides'][side])),20)
    def test_closed(self):
        for z in (-.39,-.21,0,.23,.8,1.19):
            geom=slice_at(z)
            for k,h,n in [('old',1.6,36),('lower',z+.4,56),('upper',1.2-z,56)]:
                self.assertEqual(len(geom[k]),n)
                self.assertFalse(exposed(geom[k]))
                self.assertAlmostEqual(volume(geom['points'],geom[k]),h*area(STAR))
        for height in (-.4,1.2,4):self.assertRaises(ValueError,slice_at,height)
    def test_convex_fills_notch(self):
        hull=hull_indices(STAR)
        self.assertEqual(set(hull),{0,2,4,6,8})
        self.assertGreater(area([STAR[i] for i in hull]),area(STAR)*2)
        for i,j in pairs(hull):self.assertGreater(orient(STAR[i],STAR[j],(0,0)),0)
        tris=ears(STAR)[0]
        self.assertFalse(any(all(orient(STAR[i],STAR[j],(0,0))>=0 for i,j in pairs(t))for t in tris))
    def test_collision(self):
        checks=trials()
        self.assertIsNotNone(checks['between']['original'])
        self.assertIsNone(checks['between']['pieces'])
        self.assertIsNone(checks['between']['hull'])
        self.assertIsNotNone(checks['notch']['hull'])
        self.assertIsNone(checks['notch']['pieces'])
        self.assertTrue(hit(.47,.21,.5,'pieces'))
        self.assertTrue(hit(0,.86,.5,'pieces'))
        self.assertRaises(ValueError,hit,0,0,0,'pieces',.3)
    def test_edges(self):
        triangle=[(0,0),(1,0),(0,1)]
        self.assertFalse(circle_hits((0,-.11),.1,triangle))
        self.assertTrue(circle_hits((0,-.1),.1,triangle))
        self.assertTrue(circle_hits((.5,.5),.01,triangle))
if __name__=='__main__':unittest.main()
