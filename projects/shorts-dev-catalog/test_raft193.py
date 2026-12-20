"""CPU-only tests of the teaching raft, including strict depth and physical occlusion."""
import json
import math
import unittest

import raft193 as m


class Raft(unittest.TestCase):
    def test_periodic_mesh_and_continuous_pieces(self):
        self.assertEqual([m.height(0,t) for t in (0,30,60,90,120)],[.2,0.,-.2,0.,.2])
        self.assertEqual(m.height(1,30),.2)
        for t in (0,17,60,119):
            strip=m.profile(t)
            self.assertEqual(strip,m.profile(t+120))
            self.assertEqual(len(strip),97)
            for (x,y),(nx,ny) in zip(strip,strip[1:]):
                self.assertEqual(nx-x,1/16)
                self.assertEqual(y,m.height(x,t))
                self.assertEqual(y,m.height(x-4000,t))
                self.assertEqual(y,m.height(x+1,t+30))
                self.assertEqual((y+ny)/2,m.height((x+nx)/2,t))

    def test_same_water_and_camera_only_the_rule_changes(self):
        for t in (0,30,60,91,120):
            a,b,c=[m.frame(t,k) for k in m.MODES]
            for key in ('tick','phase','seconds','profile','camera','column'):
                self.assertEqual(a[key],b[key])
                self.assertEqual(a[key],c[key])
            for name in m.PROBES:
                for key in ('water','pixel','depth','plate','plateDepth','delta','order','blocked'):
                    self.assertEqual(a['probes'][name][key],b['probes'][name][key])
                    self.assertEqual(a['probes'][name][key],c['probes'][name][key])
        self.assertEqual(m.frame(120)['seconds'],2.)
        self.assertNotEqual(m.profile(0),m.profile(60))

    def test_same_ray_front_and_behind(self):
        for slope in (.25,.39,.5):
            cam=m.camera(slope)
            self.assertAlmostEqual(sum(v*v for v in cam['forward']),1.)
            self.assertAlmostEqual(sum(a*b for a,b in zip(cam['forward'],cam['up'])),0.)
            for t in (0,30,60):
                for x in (-2.,-.23,0.,1.25,2.):
                    for z in (-1.25,-.75,0,.74):
                        r=m.sample(x,z,t,'depth',slope)
                        self.assertIsNotNone(r['plate'])
                        u,v,d=m.project(r['plate'],slope)
                        self.assertAlmostEqual(r['pixel'][0],u)
                        self.assertAlmostEqual(r['pixel'][1],v)
                        self.assertAlmostEqual(r['delta'],r['depth']-d)
                        for i in range(3):
                            self.assertAlmostEqual(r['water'][i]-r['plate'][i],
                                                   r['delta']*cam['forward'][i])
                        self.assertEqual(r['masked'],z>m.FRONT)
                        self.assertTrue(m.sample(x,z,t,'screen',slope)['masked'])
        near=m.sample(0,-1.5,30)
        well=m.sample(0,0,30)
        self.assertAlmostEqual(near['delta'],-.75*math.sqrt(1.25))
        self.assertAlmostEqual(well['delta'],-near['delta'])
        self.assertEqual((near['visible'],well['visible']),(True,False))

    def test_depth_tie_and_closed_plate_bounds(self):
        for z,kind in ((math.nextafter(m.FRONT,-1.),'front'),(m.FRONT,'equal'),
                       (math.nextafter(m.FRONT,0.),'behind')):
            r=m.sample(0,z,30)
            self.assertEqual(r['order'],kind)
            self.assertEqual(r['masked'],kind=='behind')
            self.assertTrue(m.sample(0,z,30,'screen')['masked'])
        self.assertEqual(m.sample(0,-1.75,30)['plate'],[0,-.5,-.75])
        self.assertIsNone(m.sample(0,-1.750001,30)['plate'])
        self.assertEqual(m.sample(0,1.25,30)['plate'],[0,1,-.75])
        self.assertIsNone(m.sample(0,1.250001,30)['plate'])
        for sign in (1,-1):
            self.assertTrue(m.sample(sign*2,0,30)['masked'])
            self.assertTrue(m.sample(sign*2.001,0,30)['visible'])

    def test_well_coverage_and_opaque_back_are_different(self):
        # Even the highest crest on the far edge projects below the top.
        self.assertLess(m.AMPLITUDE+m.MAX_SLOPE*(m.BACK-m.FRONT),m.RIM)
        self.assertGreater(-m.AMPLITUDE,m.BOTTOM)
        for t in range(m.PERIOD):
            for x in (-2.,0.,.875):
                for slope in (m.MIN_SLOPE,m.MAX_SLOPE):
                    inner=m.sample(x,m.BACK-.001,t,'depth',slope)
                    self.assertTrue(inner['masked'])
                    self.assertFalse(inner['blocked'])
                    far=m.sample(x,m.BACK,t,'depth',slope)
                    self.assertTrue(far['blocked'])
                    self.assertFalse(far['masked'])
        for mode in m.MODES:
            for z in (.85,1.5):
                r=m.sample(0,z,30,mode)
                self.assertTrue(r['blocked'])
                self.assertFalse(r['visible'] or r['masked'])
            self.assertTrue(m.sample(0,3.,30,mode)['visible'])
            self.assertTrue(m.sample(2.1,.85,30,mode)['visible'])

    def test_camera_and_wave_change_overlap_without_moving_the_raft(self):
        p,q=[m.sample(0,-2.25,30,'screen',k) for k in (.25,.5)]
        self.assertEqual(p['water'],q['water'])
        self.assertNotEqual(p['pixel'],q['pixel'])
        self.assertEqual([p['order'],q['order']],['front','miss'])
        self.assertEqual([p['visible'],q['visible']],[False,True])
        self.assertTrue(all(m.sample(0,-2.25,30,'depth',k)['visible'] for k in (.25,.5)))
        self.assertEqual([m.sample(0,-2.,t,'screen')['masked'] for t in (0,60)],[True,False])
        self.assertEqual([m.sample(0,-2.,t,'depth')['masked'] for t in (0,60)],[False,False])

    def test_world_grid_report(self):
        a=m.report()
        self.assertEqual(a,json.loads(json.dumps(a,allow_nan=False)))
        self.assertEqual(a,m.report())
        self.assertFalse(a['gameImplementationMeasured'] or a['changesSurface'])
        rows=[a['grid'][mode] for mode in m.MODES]
        self.assertEqual([r['insideDrawn'] for r in rows],[96,0,0])
        self.assertEqual([r['frontLost'] for r in rows],[0,64,0])
        self.assertEqual([r['drawn'] for r in rows],[354,194,258])
        for r in rows:
            self.assertEqual((r['total'],r['wall'],r['otherLost']),(480,126,0))
            self.assertEqual(r['wall']+r['masked']+r['drawn'],r['total'])
        for slope in (.25,.375,.5):
            for t in (0,17,30,60):
                r=m.grid(t,'depth',slope)
                self.assertEqual([r[k] for k in ('masked','insideDrawn','frontLost','otherLost')],
                                 [96,0,0,0])

    def test_invalid_inputs(self):
        for t in (-1,1.5,True,None):
            self.assertRaises(ValueError,m.frame,t)
        for x in (False,math.inf,math.nan,'2'):
            self.assertRaises(ValueError,m.height,x,0)
        for slope in (.1,.51,math.nan,False):
            self.assertRaises(ValueError,m.camera,slope)
        self.assertRaises(ValueError,m.frame,0,'cut')
        self.assertRaises(ValueError,m.project,[1.,2.])
        self.assertRaises(ValueError,m.sample,0,3.1,0)
        self.assertRaises(ValueError,m.frame,0,x=2.9)


if __name__=='__main__':
    unittest.main()
