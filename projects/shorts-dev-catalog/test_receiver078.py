from unittest import TestCase
from receiver078 import floor_sample
from sight078 import FLOOR, observe

class FloorProjection(TestCase):
    def test_same_ground_never_hides_itself(self):
        self.assertFalse(observe(2.70,FLOOR).visible)
        end=floor_sample(2.70)
        self.assertTrue(end.visible)
        self.assertAlmostEqual(end.cameraZ,end.nearest,places=6)

    def test_crate_edge(self):
        self.assertEqual(observe(2.67,FLOOR).tag,'ground')
        self.assertFalse(floor_sample(2.67).visible)
        self.assertTrue(floor_sample(2.68).visible)

    def test_continuous_lift(self):
        for height in range(160,311):
            self.assertEqual(floor_sample(height/100).visible,height>=268,height)
