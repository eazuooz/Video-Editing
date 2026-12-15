import math
import unittest
from score066 import VIEWS,TICKS,pose,GAME,testposes


class Counter(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len(VIEWS),55)
        self.assertEqual(GAME,{1,2,6,7,17,18,32,33,49,50,60,61})
        self.assertEqual({(p['id'],p['tick']) for p in testposes() if p['tick']==TICKS[p['id']]},set(TICKS.items()))
        with self.assertRaises(ValueError):
            pose(1,0)
        with self.assertRaises(ValueError):
            pose(38,61)

    def test_frozen_cast(self):
        start,end=pose(3,0),pose(3,60)
        self.assertEqual(start['wall'],end['wall'])
        self.assertGreater(end['eyeXY'][1]-start['eyeXY'][1],.28)
        self.assertFalse(end['extra'])
        self.assertTrue(pose(47,60)['extra'])
        self.assertTrue(pose(53,29)['overlap'])
        self.assertFalse(pose(53,30)['overlap'])

    def test_separate_cameras(self):
        a,b=pose(37,0),pose(38,60)
        self.assertEqual(a['fov'],55.)
        self.assertEqual(b['fov'],90.)
        for key in ('wall','hand','body','shadowXY','customerXY'):
            self.assertEqual(a[key],b[key])
        self.assertGreater(a['eyeXY'][0]-b['eyeXY'][0],.13)
        self.assertFalse(pose(59,30)['arm'])
        self.assertEqual(pose(59,30)['camera'],'counter')

    def test_sync(self):
        for i in (23,24,25,63,64,66,67):
            for j in range(TICKS[i]+1):
                row=pose(i,j)
                self.assertEqual(row['hand'],row['body'])
        self.assertNotEqual(pose(26,60)['hand'],pose(26,60)['body'])

    def test_rig_and_frame(self):
        for i,n in TICKS.items():
            for j in range(n+1):
                v=pose(i,j)
                for name in ('hand','body'):
                    x,y,z=v[name]
                    wrist=(x,y-.101,z-.112)
                    self.assertLess(math.dist(wrist,(.178,1.375,.060)),.46)
                for key in ('eyeXY','shadowXY','customerXY'):
                    self.assertTrue(all(.08<=q<=.92 for q in v[key]))
