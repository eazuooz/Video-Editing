from pennant073 import *
import unittest

class BridgePennant(unittest.TestCase):
    def test_connected_before_separation(self):
        verts,tri=pose()
        self.assertEqual(len(tri),56)
        self.assertEqual(len(by_edge(tri)),1)
        self.assertEqual(len(verts),len(set(k for f in tri for k in f)))
    def test_pose_matters(self):
        a,b=pose(0)[0],pose(2)[0]
        self.assertEqual(a[0],b[0])
        self.assertGreater(dist(a[42],b[42]),.2)
        self.assertNotEqual(parts(0)[1],parts(2)[1])
    def test_area_and_winding(self):
        for t in (0,.63,1.55,2.1):
            v,f=pose(t)
            for y in (-3,-.54,0,.185,.54,1.08,3):
                out=parts(t,height=y)
                before=sum(area(face,v) for face in f)
                after=0.
                for group in out:
                    vertices=group['coords']
                    for a,b,c in group['indices']:
                        after+=area((a,b,c),vertices)
                        i,j,k=vertices[a],vertices[b],vertices[c]
                        self.assertGreater((j[0]-i[0])*(k[1]-i[1])-(j[1]-i[1])*(k[0]-i[0]),0.)
                        self.assertTrue(all(group['side']*(p[1]-y)>=-1e-9 for p in [i,j,k]))
                self.assertAlmostEqual(before,after,places=10)
    def test_edge_reuse(self):
        v,f,c=clip(pose())
        self.assertEqual(len(c),10)
        self.assertEqual(len(c),len(set(c.values())))
        for k in c.values():
            self.assertAlmostEqual(v[k][1],HEIGHT)
            self.assertTrue(all(any(k in face for face in side) for side in f.values()))
    def test_separate_tails(self):
        self.assertEqual([g['side']for g in parts()],[1,-1,-1])
        self.assertEqual(len(parts(split_tail=False)),2)
        self.assertEqual(len(parts(height=2)),1)
        self.assertEqual(len(parts(height=0)),3)
        self.assertEqual(len(parts(height=1)),2)
    def test_vertex_alone_does_not_join_islands(self):
        self.assertEqual(len(by_edge([(0,1,2),(2,3,4),(0,5,1)])),2)
    def test_same_work(self):
        a=clock((4,4,4,4));b=clock()
        self.assertEqual([a['peak'],b['peak']],[28,16])
        self.assertEqual(a['work'],b['work'])
        self.assertEqual(a['total'],b['total'])
        self.assertEqual(a['late'],[4])
        self.assertEqual(b['late'],[])
    def test_not_all_loads_fit(self):
        self.assertEqual(clock(base=11)['late'],[4])
        self.assertEqual(clock(duration=(4,7,3,5))['late'],[4])
        self.assertRaises(ValueError,clock,(0,4,5,12))
        self.assertRaises(ValueError,clock,(0,5,4,6))
if __name__=='__main__':unittest.main()
