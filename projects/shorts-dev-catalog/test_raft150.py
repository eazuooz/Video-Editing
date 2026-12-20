import math
import unittest
from raft150 import connected, CHAIN, TRIANGLE, pose, report


class TestRaft(unittest.TestCase):
    def test_links_not_touch(self):
        self.assertEqual(connected(CHAIN[::-1],0),{0,1,2})
        self.assertEqual(connected((),1),{1})
        for i in range(3):
            self.assertEqual(connected(TRIANGLE[:i]+TRIANGLE[i+1:],2),{0,1,2})

    def test_centre_motion(self):
        for links in (CHAIN, ()):
            data=pose(.5,links,impulse=3)
            self.assertAlmostEqual(sum(o[0] for o in data),4.5)
        self.assertEqual([o[0] for o in report()['joined']], [.5,1.5,2.5])

    def test_transform(self):
        for f in range(31):
            a,b,c=pose(f/60,spin=math.pi)
            self.assertAlmostEqual(math.dist(a[:3],c[:3]),2,places=5)
            self.assertEqual(a[3],b[3])
            self.assertEqual(b[3],c[3])

    def test_release(self):
        r=report()
        self.assertEqual(r["held"],r["stand"])
        self.assertEqual(r["backup"],r["held"])
        self.assertEqual(r["cut"][:2],r["held"][:2])
        self.assertAlmostEqual(r["cut"][2][1],.77375)
        with self.assertRaises(ValueError):
            pose(1.)
