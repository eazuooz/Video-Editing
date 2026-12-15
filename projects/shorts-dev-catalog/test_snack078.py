import unittest
import snack078 as model

class TestSharedView(unittest.TestCase):
    def test_only_height_changes(self):
        self.assertEqual(model.seen_from_above(0,6.),(.56,'cheese'))
        for eye,front,tag in [(1.6,3.,'crate'),(2.4,6.,'cheese')]:
            cam=model.Camera(eye)
            result=cam.classify()
            self.assertEqual(result['depth'],6.)
            self.assertEqual(result['surface'],tag)
            self.assertEqual(result['first'],front)
            self.assertEqual(result['visible'],front==6.)
            self.assertTrue(cam.classify(scene=[model.SNACK])['visible'])

    def test_horizontal_fan_is_identical(self):
        for eye in (model.LOW,model.HIGH):
            cam=model.Camera(eye)
            for x in range(cam.size):
                depth,tag=cam.first((x,cam.size//2))
                self.assertEqual((depth,tag),(model.FAR,'sky'))

    def test_near_and_far_edges(self):
        self.assertAlmostEqual(model.height(model.LOW,3.),1.)
        self.assertAlmostEqual(model.height(model.HIGH,3.),1.4)
        self.assertGreater(model.height(model.HIGH,3.25),1.2)
        cam=model.Camera(2.05)
        self.assertGreater(model.height(cam.eye,3.),1.2)
        self.assertLess(model.height(cam.eye,3.25),1.2)
        self.assertEqual(cam.classify()['surface'],'crate')

    def test_height_sweep(self):
        for size in (481,961,1921):
            seen=[model.Camera(i/100,size).classify()['visible'] for i in range(160,241)]
            self.assertEqual(seen,sorted(seen))
            self.assertFalse(seen[0])
            self.assertTrue(seen[-1])
            self.assertEqual(160+seen.index(True),215)
            exact=[model.height(i/100,3.25)>1.2 for i in range(160,241)]
            self.assertEqual(seen,exact)

    def test_low_resolution_alias(self):
        # Keep the failing low-resolution counterexample for the edit.
        state=[model.Camera(h/100,121).classify()['visible'] for h in (212,214,217)]
        self.assertEqual(state,[True,False,True])

    def test_no_cross_camera_compare(self):
        a,b=[model.Camera(eye) for eye in (1.6,2.4)]
        self.assertNotEqual(a.project(model.TARGET)[0],b.project(model.TARGET)[0])
        self.assertEqual(a.classify(scene=tuple(reversed(model.SCENE))),a.classify())
        self.assertEqual(a.classify((0.,1.,3.))['visible'],True)
        self.assertEqual(b.classify((0.,0.,6.))['visible'],False)

    def test_valid_view(self):
        cam=model.Camera(model.LOW,241)
        for point in [(0.,0.,0.),(9.,0.,3.),(0.,0.,-1.),(0.,0.,15.)]:
            with self.assertRaises(ValueError):cam.project(point)
        for pix in [(-1,0),(241,1),(1,241)]:
            with self.assertRaises(ValueError):cam.first(pix)
        with self.assertRaises(ValueError):model.Camera(1.6,240)

if __name__=='__main__':unittest.main()
