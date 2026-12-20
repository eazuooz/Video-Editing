"""Geometry and volume checks for the two quasi-static fixtures."""
import json
import math
import unittest

import pivot164 as m


class Pivot(unittest.TestCase):
    def test_rim_limit_return_and_water_loss(self):
        for t in (0,59,60):
            self.assertEqual(m.bowl('rigid',t)['spilledMl'],0.)
        self.assertGreater(m.bowl('rigid',59)['lipClearance'],0.)
        self.assertAlmostEqual(m.bowl('rigid',60)['lipClearance'],0.)
        self.assertGreater(m.bowl('rigid',61)['spilledMl'],0.)
        peak=m.bowl('rigid',90)
        self.assertAlmostEqual(peak['baseDeg'],16.699244234)
        self.assertEqual(peak['spilledMl'],200.)
        self.assertAlmostEqual(peak['waterDepth'][0],m.HEIGHT)
        self.assertAlmostEqual(peak['waterDepth'][1],.020)
        returned=m.bowl('rigid',180)
        self.assertEqual(returned['remainingMl'],1000.)
        self.assertAlmostEqual(returned['lipClearance'],.03)
        self.assertGreater(m.bowl('rigid',91)['lipClearance'],0.)
        self.assertEqual(m.bowl('hinged',90)['remainingMl'],1200.)

    def test_world_surface_and_real_volume_all_tilts(self):
        for case in m.CASES:
            previous=0.
            for t in range(m.BOWL_END+1):
                r=m.frame('bowl',case,t)
                self.assertAlmostEqual(r['surface'][0][1],r['surface'][1][1])
                self.assertGreaterEqual(r['lipClearance'],-m.EPS)
                self.assertAlmostEqual(r['jointDeg']+r['baseDeg'],r['bowlDeg'])
                self.assertEqual(r['bowlDeg'] if case=='hinged' else r['jointDeg'],0.)
                self.assertEqual(r['pivot'],[0.,0.])
                self.assertAlmostEqual(math.dist(*r['support']),.34)
                a,b,c,d=r['vessel']
                self.assertAlmostEqual(math.dist(a,b),m.HEIGHT)
                self.assertAlmostEqual(math.dist(b,c),m.WIDTH)
                self.assertAlmostEqual(math.dist(c,d),m.HEIGHT)
                # Both lower corners lie above the plane of the base.
                angle=math.radians(r['baseDeg'])
                for x,y in (a,b,c,d):
                    self.assertGreater(-x*math.sin(angle)+y*math.cos(angle),-.16)
                # Shoelace area from actual rotated corners and water endpoints.
                p=[r['surface'][0],b,c,r['surface'][1]]
                area=.5*abs(sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1])))
                self.assertAlmostEqual(area*m.DEPTH*1e6,r['remainingMl'])
                self.assertAlmostEqual(r['remainingMl']+r['spilledMl'],1200.)
                self.assertGreaterEqual(r['spilledMl'],previous)
                previous=r['spilledMl']

    def test_wheel_arc_over_a_sharp_edge(self):
        self.assertAlmostEqual(m.height(m.TOUCH),m.RADIUS)
        self.assertAlmostEqual(math.hypot(m.TOUCH,m.RADIUS-m.RISE),m.RADIUS)
        self.assertAlmostEqual(m.height(0.),m.RADIUS+m.RISE)
        for x in (-1.,m.TOUCH,m.TOUCH/2,-.01,0.,1.):
            h=m.height(x)
            self.assertAlmostEqual(m.clearance(x,h),0.)
            self.assertLess(m.clearance(x,h-.0001),0.)
            self.assertGreater(m.clearance(x,h+.0001),0.)
        u=m.TOUCH/2
        self.assertLess(m.clearance(u,m.height(u)+.02),.02)

    def test_middle_then_rear_lift_and_bend_reversal(self):
        for tick,off,amount,sign in ((84,1,.09,1),(144,0,.18,-1)):
            fixed=m.cart('rigid',tick)
            joint=m.cart('hinged',tick)
            self.assertEqual(fixed['pivot'][0],joint['pivot'][0])
            self.assertEqual(fixed['jointDeg'],0.)
            self.assertEqual(fixed['touching'],2)
            self.assertAlmostEqual(fixed['gap'][off],amount)
            self.assertIsNone(fixed['contacts'][off])
            self.assertEqual(joint['gap'],[0.,0.,0.])
            self.assertAlmostEqual(joint['jointDeg'],sign*math.degrees(math.asin(.2)))
        for t in (0,m.CART_END):
            self.assertEqual(m.cart('rigid',t)['wheels'],m.cart('hinged',t)['wheels'])

    def test_every_pose_has_fixed_axles_contacts_and_no_overlap(self):
        for case in m.CASES:
            last=None
            for t in range(m.CART_END+1):
                r=m.frame('cart',case,t)
                wheels=r['wheels']
                self.assertEqual(r['pivot'],wheels[1])
                self.assertEqual(r['gap'][2],0.)
                self.assertGreaterEqual(r['touching'],2)
                self.assertAlmostEqual(r['jointDeg'],r['frontDeg']-r['rearDeg'])
                if case=='hinged':
                    self.assertEqual(r['touching'],3)
                else:
                    self.assertEqual(r['jointDeg'],0.)
                for a,b,angle in zip(wheels,wheels[1:],(r['rearDeg'],r['frontDeg'])):
                    self.assertAlmostEqual(math.dist(a,b),m.ARM)
                    self.assertAlmostEqual(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),angle)
                    self.assertGreater(b[0]-a[0],2*m.RADIUS)
                for i,((x,y),gap,c) in enumerate(zip(wheels,r['gap'],r['contacts'])):
                    if last:
                        self.assertGreater(x,last[i][0])
                    # Independent distance to floor and nearest point on the ledge.
                    self.assertGreaterEqual(y,m.RADIUS-m.EPS)
                    corner=math.dist((x,y),(max(0,x),m.RISE))
                    self.assertGreaterEqual(corner,m.RADIUS-m.EPS)
                    self.assertAlmostEqual(gap,min(y,corner)-m.RADIUS)
                    if c is None:
                        self.assertGreater(gap,0.)
                    else:
                        self.assertAlmostEqual(math.dist((x,y),c),m.RADIUS)
                        self.assertEqual(c[1],m.RISE if c[0]>=0 else 0.)
                last=wheels

    def test_invalid_inputs_and_independent_seeks(self):
        for args in (('base','rigid',0),('bowl','hinged',181),('cart','rigid',241),
                     ('cart','rigid',True),('cart','hinged',-1),('bowl','loose',0)):
            with self.assertRaises(ValueError):
                m.frame(*args)
        f=m.cart('hinged',84)
        f['wheels'][1][1]=99
        self.assertEqual(m.cart('hinged',84)['wheels'][1][1],m.RADIUS)
        r=m.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r,m.report())
        self.assertEqual(r['firstLossTick'],61)
        self.assertEqual(r['minContacts'],{'rigid':2,'hinged':3})


if __name__=='__main__':
    unittest.main()
