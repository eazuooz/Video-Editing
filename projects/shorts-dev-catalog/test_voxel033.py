"""Check exposed geometry, animation transitions and negative controls without starting Unity."""
import unittest
from itertools import product
from math import hypot
import mesh033,score033

class Voxel(unittest.TestCase):
    def test_all_subsets_of_eight(self):
        positions=list(product((0,1),repeat=3))
        for mask in range(256):
            shape={p for k,p in enumerate(positions) if mask&(1<<k)}
            faces=mesh033.surface(shape)
            # Count shared contacts as unordered pairs, independent of the neighbor loop.
            shared=sum(sum(abs(x-y) for x,y in zip(a,b))==1 for a in shape for b in shape if a<b)
            self.assertEqual(len(faces),6*len(shape)-2*shared)
            keys={tuple(sorted(tuple(v) for v in f['quad'])) for f in faces}
            self.assertEqual(len(keys),len(faces))
    def test_colocated_faces_removed(self):
        shape=mesh033.make()
        self.assertEqual(len(shape['pair']),10)
        self.assertFalse(any(all(v[0]==1 for v in q['quad'])for q in shape['pair']))
        self.assertEqual([(q['cell'],q['normal'])for q in shape['rightGone'] if q['changed']],
                         [([15,2,2],[1,0,0])])
    def test_appearance_changes_but_the_number_does_not(self):
        p=mesh033.make()
        def as_set(key):return {(tuple(f['cell']),tuple(f['normal']))for f in p[key]}
        whole,missing=as_set('eight'),as_set('seven')
        self.assertEqual((len(whole),len(missing),len(whole&missing)),(24,24,21))
        for a,b in missing-whole:
            self.assertEqual([x+y for x,y in zip(a,b)],[1,1,1])
    def test_each_contour_edge_touches_the_same_circle(self):
        model=mesh033.contour()
        ring=model['ring']
        for (a,b),(u,v) in zip(ring,ring[1:]+ring[:1]):
            self.assertAlmostEqual((a*v-b*u)/hypot(u-a,v-b),model['radius'])
    def test_step_thresholds(self):
        for i,initial,final in [(8,'stack','hollow'),(30,'leftRight','rightGone'),(37,'eight','seven')]:
            self.assertEqual([score033.expected(score033.pose(i,t))[0] for t in (.499,.5,.501)],
                             [initial,final,final])
        with self.assertRaises(AssertionError):score033.pose(12,1.001)
        with self.assertRaises(KeyError):score033.pose(10,.5)

if __name__=='__main__':unittest.main()
