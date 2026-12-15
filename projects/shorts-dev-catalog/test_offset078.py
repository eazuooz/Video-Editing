from unittest import TestCase
from score078 import pose, project, TICKS
from sight078 import observe, FLOOR
from receiver078 import floor_sample

class Offset(TestCase):
    def test_sample_columns(self):
        left=pose(36,TICKS[36])
        target=left['marks'][-3:]
        self.assertLess(target[0]*3/target[2],-1)
        self.assertEqual(observe(1.6,target).xy,(288,576))
        self.assertEqual(observe(1.6,pose(35,TICKS[35])['marks'][-3:]).xy,(480,576))
        self.assertTrue(observe(1.6,target).visible)
        self.assertLess(project(left,target)[1],project(left,(-1,1.2,3))[1])
    def test_shadow_tip(self):
        for step in range(TICKS[73]+1):
            s=pose(73,step)
            h=s['eye']
            self.assertEqual(h*3.25/(h-1.2)<FLOOR[2],floor_sample(h).visible)
