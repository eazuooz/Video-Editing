from unittest import TestCase
from series import R
from flockrig082 import setup
from collections import Counter


class TestRig(TestCase):
    def test_legs_and_materials(self):
        d=setup(R)
        self.assertEqual(Counter(d['joints']),{0:299,1:30,2:30,3:25,4:25})
        self.assertEqual(sorted(Counter(d['slots']).values()),[244,508])
        self.assertEqual(d['size'],[.4867685,.5733721,1.])
        for leg in range(1,5):
            x,y,z=d['pivots'][3*leg:3*leg+3]
            self.assertEqual(x>.5,leg in (2,4))
            self.assertEqual(z>.5,leg>2)
            self.assertEqual(y,.395)
            heights=[d['xyz'][3*k+1] for k,j in enumerate(d['joints']) if j==leg]
            self.assertLess(min(heights),.004)
            self.assertGreater(max(heights),y)
