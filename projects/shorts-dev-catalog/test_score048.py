import unittest
from math import dist
from score048 import *

def v(p):return p["x"],p["y"],p["z"]
class Stairs(unittest.TestCase):
    def test_skeleton_for_every_shot(self):
        for i in range(2,49):
            if i in GAME:continue
            for k in range(span(i)[1]+1):
                row=pose(i,k)
                for l in row['legs']:
                    self.assertAlmostEqual(dist(v(l["hip"]),v(l["knee"])),.45,places=5)
                    self.assertAlmostEqual(dist(v(l["knee"]),v(l["foot"])),.45,places=5)
                for a,b in zip(row["arm"],row["arm"][1:]):
                    self.assertAlmostEqual(dist(v(a),v(b)),.3,places=5)

    def test_same_pose_and_foot_contact(self):
        for i in (5,6,46,47):
            p=pose(i,span(i)[1])
            self.assertEqual((p["rise"],p["phase"],p["yaw"]),(.03,0,0))
        self.assertGreater(pose(15,48)["legs"][0]["miss"],.14)
        self.assertLess(pose(19,48)["legs"][0]["miss"],.00001)
        self.assertAlmostEqual(pose(30,30)["legs"][0]["miss"],.111385,places=5)
        self.assertEqual([p["miss"] for p in pose(32,48)["legs"]],[0,0])

    def test_bend_and_swing(self):
        knees=[pose(25,k)["legs"][0] for k in range(85)]
        self.assertEqual(len(set(v(l["foot"]) for l in knees)),1)
        self.assertGreater(len(set(v(l["knee"]) for l in knees)),60)
        swing=[pose(38,k)["legs"] for k in (0,42,84)]
        self.assertEqual(len(set(v(a["foot"])for a,b in swing)),1)
        self.assertTrue(all(b["miss"]==0 for a,b in swing))
        self.assertGreater(swing[1][1]["foot"]["y"],.33)
        self.assertLess(dist(v(pose(44,84)["arm"][-1]),RAIL),.001)
