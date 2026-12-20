"""Independent side and attachment checks for the tank experiment."""
import json
import math
import unittest

import axis158 as tank


class Tank(unittest.TestCase):
    def test_rebuild_changes_only_dimensions_at_switch(self):
        for t in range(tank.END+1):
            row = tank.frame('swap', t)
            self.assertEqual(row['localSize'], [3,2,6] if t < 60 else [3,6,2])
            self.assertEqual(row['angleX'], 0)
            self.assertEqual(row['cap']['axis'], [0,0,1])
            self.assertEqual(row['boundsZY'], [-3,1,3,3] if t < 60 else [-1,1,1,7])
            self.assertEqual(row['postTops'], row['marks'])
            self.assertTrue(all(row['padsTouch']) and all(row['marksMeet']))
            if t < 60:
                self.assertEqual(row, dict(tank.frame('base', t), case='swap'))

    def test_equal_outlines_different_cap_and_marks(self):
        a,b = (tank.frame(k,120) for k in ('swap','turn'))
        self.assertEqual(sorted(a['sideZY']),sorted(b['sideZY']))
        self.assertEqual(a['boundsZY'],b['boundsZY'])
        self.assertEqual(a['cap']['tip'], [0,4,1.25])
        self.assertEqual(b['cap']['tip'], [0,7.25,0])
        self.assertEqual(b['cap']['axis'], [0,1,0])
        self.assertEqual(b['localSize'], [3,2,6])
        self.assertEqual(b['marks'], [[x,4+z,1] for x,_,z in tank.POSTS])
        self.assertEqual(b['padsTouch'], [True]*4)
        self.assertEqual(b['marksMeet'], [False]*4)
        self.assertEqual(sum(a['marksMeet']),4)

    def test_clearance_during_rigid_motion(self):
        start = tank.frame('turn',0)
        self.assertEqual(start,dict(tank.frame('base',0),case='turn'))
        self.assertEqual([tank.frame('turn',t)['centre'][1] for t in (0,30,90,120)], [2,5,5,4])
        self.assertEqual(tank.frame('turn',60)['angleX'], -45)
        last = 0
        for t in range(tank.END+1):
            row = tank.frame('turn',t)
            angle = row['angleX']
            self.assertTrue(-90 <= angle <= last)
            last = angle
            self.assertEqual(row['localSize'],start['localSize'])
            gap = row['clearance']
            self.assertGreaterEqual(gap,0)
            if 30 <= t <= 90:
                self.assertGreaterEqual(gap,4-math.sqrt(10)-1e-12)
            on = t in (0,120)
            self.assertEqual(gap == 0,on)
            self.assertEqual(row['padsTouch'],[on]*4)
            self.assertEqual(row['marksMeet'],[t==0]*4)
            for a,b,c in zip(row['marks'],start['marks'],row['postTops']):
                self.assertEqual(b,c)
                self.assertAlmostEqual(math.dist(a,row['cap']['tip']),
                                       math.dist(b,start['cap']['tip']))
            points = row['sideZY']
            for j in range(4):
                self.assertAlmostEqual(math.dist(points[j],points[(j+1)%4]),(6,2)[j%2])

    def test_projected_area_and_body_volume(self):
        for case in tank.CASES:
            for t in range(tank.END+1):
                row = tank.frame(case,t)
                side = row['sideZY']
                area = sum(z*y1-y*z1 for (z,y),(z1,y1) in zip(side,side[1:]+side[:1]))/2
                self.assertAlmostEqual(area,12)
                self.assertEqual(row['bodyVolume'],36)
                self.assertAlmostEqual(area*row['localSize'][0],row['bodyVolume'])
                cap = row['cap']
                self.assertAlmostEqual(math.dist(cap['base'],cap['tip']),tank.CAP_DEPTH)
                self.assertAlmostEqual(math.dist(row['centre'],cap['base']),row['localSize'][2]/2)
                self.assertAlmostEqual(math.dist(cap['axis'],[0,0,0]),1)
                self.assertEqual(row['postTops'],[list(p) for p in tank.POSTS])
                self.assertEqual(json.loads(json.dumps(row,allow_nan=False)),row)
        # The bounding rectangle overcounts the tilted body.
        a,b,c,d = tank.frame('turn',60)['boundsZY']
        self.assertAlmostEqual((c-a)*(d-b),32)

    def test_inputs_and_report(self):
        for case,t in (('side',30),('swap',True),('base',1.),('turn',-1),('turn',121)):
            with self.assertRaises(ValueError):
                tank.frame(case,t)
        report=tank.report()
        self.assertEqual(json.loads(json.dumps(report,allow_nan=False)),report)
        self.assertEqual(report['swapAt'],60)
        self.assertEqual([r['aligned'] for r in report['snapshots'].values()], [4,4,0])
        self.assertFalse(report['engineMeasured'] or report['gameImplementation'])
        report['postTops'][0][0]=100
        self.assertEqual(tank.report()['postTops'][0][0],-1)


if __name__=='__main__':
    unittest.main()
