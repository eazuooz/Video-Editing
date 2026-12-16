from unittest import TestCase
from collections import Counter
import tiles095 as t


class TileTest(TestCase):
    def test_two_triangles_once_per_pixel(self):
        for x in range(5):
            a,b=t.quad('car',x,2,x+4,6)
            visits=Counter(p for g in t.direct([a,b]) for p in g)
            self.assertEqual(visits,Counter((i,j) for i in range(x,x+4) for j in range(2,6)))

    def test_same_screen_at_every_tile_size(self):
        for left in range(5):
            faces=t.scene(left)
            outside=t.direct(faces)
            self.assertEqual(t.stores(outside),96)
            for width in (1,2,4,8):
                done=t.simulate(faces,width)
                self.assertEqual(t.stores(done),64)
                self.assertEqual(t.image(outside),t.image(done))
                self.assertEqual(len(done),64//(width*width))

    def test_repeated_pixel_and_one_extra_pass(self):
        faces=t.scene()
        p=3,3
        self.assertEqual([g[p] for g in t.direct(faces) if p in g],['road','paint','car'])
        self.assertEqual([g[p] for g in t.simulate(faces) if p in g],['car'])
        saved=t.simulate(faces,flush_after=(3,))
        self.assertEqual(t.stores(saved),128)
        self.assertEqual(t.image(saved),t.image(t.direct(faces)))
        self.assertEqual(Counter(t.image(saved).values()),dict(road=40,car=16,paint=8))

    def test_edges_and_order(self):
        faces=t.scene()
        bins=t.bins(faces,4)
        self.assertEqual(len(bins),4)
        self.assertTrue(all(any(i in z for i in (4,5)) for z in bins))
        self.assertNotEqual(t.image(t.direct(faces)),t.image(t.direct(faces[::-1])))
        for k in (-1,0,1.5,3,9):
            with self.assertRaises(ValueError):t.simulate(faces,k)
        with self.assertRaises(ValueError):t.scene(5)
