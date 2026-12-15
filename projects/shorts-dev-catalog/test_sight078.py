import unittest
import numpy as np
import sight078 as s

class VisibilityAndShadow(unittest.TestCase):
    def test_flat_fan(self):
        self.assertTrue(s.hovering())
        fan=list(s.fan(s.LOW,wall=True))
        self.assertEqual(len(fan),17)
        self.assertEqual(fan[8][2],4.)
        self.assertGreater(fan[2][2],4.)
        self.assertEqual(fan[-1][2],fan[0][2])
        self.assertRaises(ValueError,list,s.fan(s.LOW,count=0))

    def test_cross_section(self):
        self.assertEqual(s.segment(s.LOW,s.TARGET),(0.,1.,3.))
        self.assertAlmostEqual(s.segment(2.05,s.TARGET)[2],3.09090909)
        self.assertAlmostEqual(s.segment(s.HIGH,s.TARGET)[2],6.)
        for h in s.elevations():
            p=s.segment(h,s.TARGET)
            self.assertEqual(p[2]==6.,s.observe(h).visible)
        self.assertRaises(ValueError,s.segment,s.LOW,(1.,.4,6.))

    def test_surface_near_visible_mark_still_in_shadow(self):
        self.assertFalse(s.observe(s.LOW,s.TARGET).visible)
        self.assertTrue(s.observe(s.HIGH,s.TARGET).visible)
        self.assertFalse(s.observe(s.HIGH,s.FLOOR).visible)
        self.assertTrue(s.observe(s.LAMP,s.FLOOR).visible)

    def test_raster(self):
        for h in (s.LOW,2.05,2.14,2.15,s.HIGH,s.LAMP):
            a=s.scan(h)
            self.assertEqual(a.shape,(961,961))
            self.assertFalse(a.flags.writeable)
            for x,y,v,_ in s.probes(h):self.assertAlmostEqual(a[y,x],v,places=6)
            u,v=s.observe(h).xy
            self.assertAlmostEqual(a[v,u],s.observe(h).nearest)
        self.assertRaises(ValueError,s.scan,1.2)

    def test_viewpoint_stays_separate(self):
        q=s.observe(s.LOW)
        g=s.observe(s.HIGH)
        self.assertNotEqual(q.xy,g.xy)
        self.assertFalse(q.visible)
        self.assertTrue(g.visible)
        self.assertEqual(q.cameraZ,g.cameraZ)
        self.assertNotEqual(q.nearest,g.nearest)
        self.assertGreater(abs(s.scan(s.HIGH)[q.xy[1],q.xy[0]]-g.nearest),.2)

if __name__=='__main__':unittest.main()
