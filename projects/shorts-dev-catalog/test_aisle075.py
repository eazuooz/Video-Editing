import math,unittest
from aisle075 import *

class WarehousePath(unittest.TestCase):
    def test_crossing_is_unique(self):
        self.assertEqual([x['route']for x in paths()['clear']['route']],['front'])
        self.assertEqual([x['route']for x in paths()['frontOnlyLocked']['route']],['switch','side'])
        self.assertEqual([x['route']for x in paths()['detour']['route']],['switch','rear'])
    def test_side_does_not_let_the_high_box_pass(self):
        for height in (0,99,120,159):
            with self.assertRaisesRegex(ValueError,'closed'):
                validate_path('side',dict(front=0,side=height,rear=220),160)
    def test_threshold(self):
        self.assertEqual(validate_path('side',dict(side=100),100),['side'])
        self.assertEqual(paths()['belowLimit']['route'][-1]['route'],'rear')
        self.assertEqual(paths()['lower']['route'][-1]['route'],'side')
    def test_closed_front(self):
        with self.assertRaisesRegex(ValueError,'closed'):
            validate_path('front',dict(front=0),160)
    def test_fees_do_not_depend_on_pixel_length(self):
        self.assertEqual(paths()['detour']['final'],12)
        self.assertEqual(paths()['lower']['final'],10)
        self.assertEqual(paths()['detour']['forecast'],[5,7,9])
        self.assertEqual(paths()['lower']['forecast'],[5,7,7])
    def test_turns_and_docks(self):
        for name,points in ROUTES.items():
            for t,pt in [(0.,points[0]),(1.,points[-1])]:
                (x,z),heading,_=ride(name,t)
                self.assertAlmostEqual(x,pt[0]);self.assertAlmostEqual(z,pt[1])
                self.assertAlmostEqual(heading,0.)
            a=ride(name,0)
            for step in range(1,721):
                b=ride(name,step/720)
                self.assertLessEqual(a[2],b[2])
                self.assertLess(math.dist(a[0],b[0]),.031)
                self.assertLess(abs(shortest(a[1],b[1])),7)
                a=b
    def test_transfer(self):
        for low in (True,False):
            self.assertAlmostEqual(unload(.5,low)[1],.32)
            self.assertEqual(unload(.5,low)[2],DOCK[1])
            self.assertAlmostEqual(unload(1.,low)[2],TRAY[1])
    def test_out_of_range(self):
        for t in [-.01,1.01,float('nan')]:
            with self.assertRaises(ValueError):ride('rear',t)
            with self.assertRaises(ValueError):unload(t)
