"""Check sampled poses, the order of changes and displayed values."""
import unittest
from fractions import Fraction as Q
import airtime056 as air
import score056 as s


def end(line):
    return s.pose(line,s.TICKS[line])["actors"]


class Presentation(unittest.TestCase):
    def test_discrete_first_descent(self):
        half = air.integration(4)[-1]
        self.assertEqual(s.update(half, Q(1,4)), air.State(Q(3,4), 0, -2))
        self.assertEqual(air.state_at("uniform", Q(3,4)).height, Q(3,4))
        for dt in (0, -1):
            with self.assertRaises(ValueError):
                s.update(half, dt)

    def test_every_clock(self):
        self.assertEqual(s.GAME,{1,2,8,9,16,17,24,37,38,59,60})
        for i,d in s.TICKS.items():
            for j in range(d+1):
                x=s.pose(i,j)
                self.assertEqual(len(x["actors"]),2 if x["view"] in (2,3,5) else 1)
                for a in x["actors"]:
                    self.assertTrue(0.5<=a["x"]<=3.5)
                    self.assertTrue(0<=a["y"]<=1.44)
                    self.assertTrue(0<=a["phase"]<60)

    def test_same_peak_then_early_contact(self):
        self.assertEqual([a["y"] for a in end(12)],[1,1])
        self.assertEqual([a["y"] for a in end(13)],[.75,0])
        self.assertEqual([a["t"] for a in end(14)],[1,.75])

    def test_height_control(self):
        self.assertEqual([a["v"] for a in end(21)],[3.12,4])
        self.assertEqual([a["y"] for a in end(22)],[.9516,1.44])

    def test_assist_and_marker(self):
        self.assertFalse(end(26)[0]["light"])
        self.assertTrue(end(27)[0]["light"])
        self.assertFalse(end(28)[0]["light"])
        self.assertEqual([a["dx"] for a in end(33)],[.5,.5])
        self.assertEqual([a["y"] for a in end(33)],[0,.75])
        self.assertEqual([a["dx"] for a in end(35)],[.5,.75])
        self.assertEqual([a["landedInside"] for a in end(36)],[False,True])

    def test_update_order(self):
        self.assertEqual([(end(i)[0]["v"],end(i)[0]["y"]) for i in (40,44,47,48,49,50)],
                         [(4,0),(2,0),(2,.5),(0,.5),(0,.5),(-2,0)])
        self.assertEqual([end(i)[0]["y"] for i in (51,54,55)],[.5,.75,.9666667])
        self.assertEqual([d["y"] for d in end(58)[0]["dots"]],[0,.5,.5])
        self.assertEqual(len(s.pose(58,35)["actors"][0]["dots"]),1)
        self.assertEqual(len(s.pose(58,36)["actors"][0]["dots"]),2)
