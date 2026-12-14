import unittest
from score045 import durations,pose,lane,scene,testposes

class TwoChoices(unittest.TestCase):
    def test_touch_is_not_a_safe_landing(self):
        s=pose(23,durations[23])
        self.assertEqual((s['bag0'],s['hand0'],s['bag1'],s['hand1']),(3,0,0,3))
        for i in (20,21,22,23,24,25):
            for t in range(durations[i]+1):
                s=pose(i,t)
                self.assertEqual((s['x0'],s['y0']),(s['x1'],s['y1']))
        end=[pose(i,durations[i]) for i in (21,24,25)]
        self.assertEqual([(r['bag0'],r['bag1'],r['hand1'])for r in end],[(3,0,0),(3,0,0),(3,3,0)])
        self.assertLess(end[1]['y1'],0)
        self.assertEqual(end[2]['y1'],0)

    def test_clock_retracts_before_late_landing(self):
        rows=[pose(38,t) for t in (30,44,45,46,54)]
        self.assertEqual([r['timer1']for r in rows],[200,293,300,307,360])
        self.assertEqual([r['bridge1']for r in rows],[1,1,0,0,0])
        self.assertEqual(rows[0]['y0'],0)
        self.assertGreater(rows[1]['y1'],0)
        self.assertEqual(rows[2]['y1'],0)
        self.assertLess(rows[3]['y1'],0)
        self.assertGreater(rows[2]['x0'],36500)
        self.assertLess(rows[2]['x1'],36500)
        self.assertEqual(rows[-1]['hand1'],0)

    def test_two_attempts_and_one_try(self):
        self.assertEqual([lane(i,1,0)['bag']for i in (13,14,15,17)],[2,2,2,1])
        self.assertEqual([lane(i,1,1)['bag']for i in (14,15)],[0,3])
        self.assertEqual([lane(i,1,1)['gems']for i in (7,8)],[1,3])

    def test_side_and_top(self):
        for k in (0,1):self.assertEqual(lane(30,1,k)['gate'],0)
        self.assertEqual([lane(31,1,k)['gate'] for k in (0,1)],[0,1])

    def test_resource_is_spent(self):
        self.assertEqual([(lane(i,1,0)['charge'],lane(i,1,0)['life'])for i in (41,42,43)],[(1,2),(0,3),(1,2)])
        self.assertEqual(lane(43,1,1)['life'],1)
        self.assertEqual(lane(48,1,0)['bag'],0)
        self.assertEqual(lane(48,1,1)['bag'],3)

    def test_projection_safety(self):
        self.assertEqual({s['view']for s in testposes()},set(range(1,9)))
        for i,d in durations.items():
            for t in range(d+1):
                s=pose(i,t)
                for k in '01':
                    self.assertTrue(-80000<=s['x'+k]<=80000)
                    self.assertTrue(-17000<=s['y'+k]<=30500)
                    self.assertTrue(0<=s['phase'+k]<60)
if __name__=='__main__':unittest.main()
