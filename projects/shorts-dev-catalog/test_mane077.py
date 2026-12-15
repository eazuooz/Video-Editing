import unittest
import numpy as np
import mane077 as m


class TestMane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames=list(m.simulate())
        cls.p=m.plant()

    def test_strip_and_area(self):
        faces=m.crest().faces
        self.assertEqual(faces.shape,(28,3,3))
        self.assertEqual(len(np.unique(m.crest().ids)),24)
        counts=np.bincount(self.p.triangle)
        expected=m.area(faces)*100/m.area(faces).sum()
        self.assertLess(np.max(abs(counts-expected)),1.)
        self.assertTrue(np.all(self.p.weights>0))
        np.testing.assert_allclose(self.p.weights.sum(1),1.,atol=1.e-12)

    def test_barycentric_roots(self):
        self.assertEqual(len(self.frames),76)
        for frame in self.frames:
            moved=m.turn(m.crest().faces,frame['yaw'])
            exact=(moved[self.p.triangle]*self.p.weights[:,:,None]).sum(1)
            np.testing.assert_allclose(frame['lines'][:,0],exact,atol=1.e-10)
        # Rigidly moving the original root independently can drift off a skinned triangle.
        last=self.frames[-1]
        self.assertGreater(np.max(abs(last['roots']-m.turn(self.p.roots,last['yaw']))),1.e-5)

    def test_uv_lookup(self):
        uvs=m.blend(m.crest().uv[self.p.triangle],self.p.weights)
        np.testing.assert_allclose(uvs,self.p.uv)
        for half in np.split(m.swatch(uvs),2):
            colors,counts=np.unique(half,return_counts=True)
            self.assertEqual(len(colors),2)
            self.assertGreaterEqual(min(counts),18)
            self.assertGreaterEqual(np.count_nonzero(np.diff(half)),3)
        np.testing.assert_array_equal(m.swatch(uvs),m.swatch(uvs+[1,0]))

    def test_clumps(self):
        a,b=m.style(0.),m.style(.52)
        np.testing.assert_allclose(a[:,0],b[:,0],atol=1.e-10)
        with self.assertRaises(ValueError):m.style(1.01)
        g=self.p.guides[self.p.assigned]
        self.assertLess(np.linalg.norm(b[:,-1]-b[g,-1]),np.linalg.norm(a[:,-1]-a[g,-1]))

    def test_transfer(self):
        self.assertEqual(len(self.p.guides),10)
        np.testing.assert_array_equal(self.p.side[self.p.guides[self.p.assigned]],self.p.side)
        for f in self.frames:
            lines=f['lines']
            self.assertEqual(lines.shape,(100,7,3))
            guides=self.p.guides
            np.testing.assert_allclose(lines[guides],f['guides'],atol=1.e-10)
            displacement=lines-f['target']
            np.testing.assert_allclose(displacement,displacement[guides][self.p.assigned],atol=1.e-10)
            np.testing.assert_allclose(np.linalg.norm(np.diff(f['guides'],axis=1),axis=2),
                np.linalg.norm(np.diff(f['target'][guides],axis=1),axis=2),atol=1.e-10)

    def test_swing_after_stop(self):
        f=self.frames
        np.testing.assert_allclose(f[31]['roots'],f[-1]['roots'])
        # The tip overshoots and passes the same point again on its way back.
        tips=np.asarray([s['lines'][:,-1] for s in f[31:]])
        self.assertGreater(np.max(abs(tips[1:]-tips[0])),.02)
        self.assertGreater(np.max(np.ptp(tips,axis=0)),.04)
        self.assertGreater(np.max(abs(tips[1]-tips[0])),.004)
        self.assertLess(np.max(abs(f[-1]['lines']-f[-1]['target'])),.004)

if __name__=='__main__':unittest.main()
