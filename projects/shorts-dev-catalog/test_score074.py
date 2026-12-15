import math
import unittest
import score074 as s
from cake074 import orient, hit


class CakeShots(unittest.TestCase):
    def test_scene_ids(self):
        self.assertEqual(set(s.VIEWS),set(range(1,93))-{1,2,9,10,23,24,48,49,75,76,89,90})
        all_rows=list(s.testposes())
        self.assertEqual(len(all_rows),620)
        for row in all_rows:
            self.assertEqual(len(row['faces'])%10,0)
            self.assertEqual(len(row['lines'])%8,0)
            self.assertEqual(len(row['things'])%9,0)
            self.assertTrue(row['faces'] or row['things'])
    def test_which_side(self):
        self.assertEqual(s.pose(21,60)['flags'],0)
        self.assertEqual(s.pose(22,30)['flags'],1)
        self.assertEqual(s.pose(25,30)['stats'],[0,0])
        self.assertEqual(s.pose(32,30)['stats'],[1,2])
        self.assertEqual(s.D[1],s.E[1])
        self.assertEqual(s.normal_at_cut()['position'][:2],s.E)
    def test_area_preserved(self):
        area=abs(orient(s.A,s.B,s.C))
        for part in (.25,.27,.375,.5):
            tiles=list(s.stripes(part))
            self.assertEqual(set(k for _,k in tiles),{8,11})
            self.assertAlmostEqual(sum(abs(orient(*r)) for r,_ in tiles),area)
    def test_stripes(self):
        # The texture must be affine on the entire original face after the split.
        def uv(p):return (p[0]-s.A[0])/(s.C[0]-s.A[0])+(p[1]-s.A[1])/(s.B[1]-s.A[1])
        self.assertNotAlmostEqual(uv(s.E),s.texture_triangles(.5)[0][-1][2])
        for tri in s.texture_triangles(.25):
            for p in tri:self.assertAlmostEqual(uv(p),p[2])
        self.assertEqual(s.pose(38,60)['faces'],s.pose(42,60)['faces'])
        self.assertNotEqual(s.pose(39,60)['faces'],s.pose(42,60)['faces'])
    def test_direction(self):
        self.assertAlmostEqual(s.pose(45,60)['stats'][0],math.sqrt(.52))
        self.assertAlmostEqual(s.pose(46,60)['stats'][0],1.)
        x,y,z=s.normal_at_cut()['normal']
        self.assertAlmostEqual(x*.68-y*.24,0)
        self.assertEqual(z,0)
    def test_ear_progress(self):
        self.assertEqual(s.FIRST,((9,0,1),[5]))
        self.assertEqual([s.pose(i,s.TICKS[i])['stats'] for i in [63,65,66,70,71]],
                         [[1,9],[7,3],[8,0],[8,10],[18,10]])
    def test_seam(self):
        self.assertEqual(len(s.pose(91,30)['faces'])+360,len(s.pose(92,60)['faces']))
        self.assertEqual(len(s.pose(73,60)['faces'])+180,len(s.pose(74,60)['faces']))
    def test_actual_stops(self):
        for mode,case,frame in [('original','between',21),('hull','notch',14)]:
            p,block=s.path(mode,1,case)
            self.assertTrue(block)
            self.assertFalse(hit(*p,mode))
            self.assertEqual(p,s.path(mode,(frame-1)/120,case)[0])
            self.assertNotEqual(p,s.path('pieces',1,case)[0])
        self.assertEqual([s.pose(i,60)['flags']for i in [82,84,86,88]],[1,0,1,0])
    def test_render_axes(self):
        p=s.vertex((1,2,3))
        self.assertEqual(p,(1,3,2))
        x,y,z=s.vertex((1,2,3),turn=math.pi)
        self.assertAlmostEqual(y,-3)
        self.assertAlmostEqual(z,-2)
