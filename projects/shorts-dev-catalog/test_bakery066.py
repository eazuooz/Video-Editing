import unittest
from bakery066 import WALL, observe, screen, wall_point


class TwoViews(unittest.TestCase):
    def test_raising_only_the_visible_hand(self):
        low = observe(0,0)
        for i in range(1,61):
            wrong, fixed = observe(i/60,0), observe(i/60,i/60)
            self.assertEqual(low.on_wall,wrong.on_wall)
            self.assertEqual(low.customer,wrong.customer)
            self.assertGreater(wrong.hand[1],low.hand[1])
            self.assertEqual(wrong.hand,fixed.hand)
            self.assertGreater(fixed.on_wall[1],low.on_wall[1])
            self.assertGreater(fixed.customer[1],low.customer[1])

    def test_camera_changes_only_screen_model(self):
        for t in (0.,.5,1.):
            a,b = observe(t,t,55),observe(t,t,90)
            self.assertGreater(a.width,b.width)
            self.assertEqual(a.customer,b.customer)
            self.assertEqual(a.on_wall,b.on_wall)
            for frame in (a,b):
                self.assertLess(frame.on_wall[0],.5)
                self.assertTrue(.5 < frame.hand[0] < 1-frame.width/2)
                self.assertTrue(.05 < frame.hand[1] < .9)

    def test_shadow_depth_and_invalid_poses(self):
        self.assertAlmostEqual(wall_point((.1,1.5,1))[1],1.32)
        for p in [(0,0,WALL),(0,1,float("nan"))]:
            with self.assertRaises(ValueError):
                wall_point(p)
        for z,a in [(0,70),(1,0),(1,180)]:
            with self.assertRaises(ValueError):
                screen((1,2,z),a)
        with self.assertRaises(ValueError):
            observe(-.1,.9)
