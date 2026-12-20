"""Geometry, projection and sparse lookup probes only. No renderer."""
from collections import Counter
import json
import math
import unittest

import shard176 as m


class Shard(unittest.TestCase):
    def test_closed_hull_and_fixed_projection(self):
        tower=m.geometry()
        edges=Counter((a,b) for f in tower['triangles'] for a,b in zip(f,f[1:]+f[:1]))
        self.assertEqual(len(tower['vertices']),9)
        self.assertEqual(len(tower['triangles']),14)
        for (a,b),n in edges.items():
            self.assertNotEqual(a,b)
            self.assertEqual(n,1)
            self.assertEqual(edges[b,a],1)
        for view in m.VIEWS:
            base=m.frame('clean',0,view)
            for t in range(m.END+1):
                f=m.frame('sequence',t,view)
                self.assertEqual(f['camera'],base['camera'])
                self.assertEqual(f['projected'],base['projected'])
                self.assertEqual(tower,m.geometry())
                self.assertTrue(all(0<=v<=1 for v in f['fx'].values()))
            for name in ('clock','door','east'):
                p=base['projected'][name]
                back=m.wall(*p[:2],view)
                self.assertLess(math.dist(back,tower['marks'][name]),1e-10)
        self.assertEqual(m.project(m.MARKS['clock']),[360.,144.,10.])
        self.assertLess(math.dist(m.project(m.MARKS['clock'],'side'),[360.,144.,10.]),1e-10)
        self.assertEqual(m.project(m.MARKS['east']),[414.,144.,10.])
        self.assertAlmostEqual(m.project(m.MARKS['east'],'side')[0],399.6330275)
        self.assertIsNone(m.wall(180,100))

    def test_grey_affects_colour_only(self):
        p=m.probe('mono',24,420,130)
        self.assertEqual(p['read'],[420.,130.])
        grey=m.shade(p,lambda x,y:m.COLOUR)
        for v in grey:
            self.assertAlmostEqual(v,.4706)
        self.assertEqual(m.shade(m.probe('clean',24,420,130),lambda x,y:m.COLOUR),list(m.COLOUR))

    def test_lens_smooth_and_local(self):
        r=[m.probe('lens',24,x,144)['read'][0] for x in range(360,570)]
        self.assertEqual(r[0],360.)
        self.assertAlmostEqual(r[72],419.04)
        self.assertTrue(all(x<y for x,y in zip(r,r[1:])))
        self.assertEqual(r[144:],list(range(504,570)))
        self.assertAlmostEqual(720-m.probe('lens',24,288,144)['read'][0],r[72])

    def test_one_half_then_both_halves_and_stable_world_ray(self):
        self.assertEqual(m.probe('lower',24,360,134)['read'],[360.,134.])
        self.assertEqual(m.probe('lower',24,360,154)['read'],[384.,136.])
        self.assertEqual(m.probe('split',24,360,134)['read'],[336.,152.])
        self.assertEqual(m.probe('split',24,360,144)['part'],1)
        self.assertEqual(m.probe('split',24,360,144-1e-6)['part'],0)
        for a,b,n,d,x,y in m.CUTS:
            self.assertEqual(a*x+b*y,0)
            self.assertEqual(math.hypot(a,b),n)
        before=m.wall(360,154)
        displayed=m.wall(*m.probe('split',24,360,154)['read'])
        self.assertAlmostEqual(math.dist(before,displayed),30/36)
        self.assertEqual(before,m.wall(360,154))
        self.assertEqual(m.report()['offsetJump'],60.)

    def test_seam_is_final_and_respects_width(self):
        for d,alpha in ((0,1),(1,1),(2,1),(2.5,.5),(3,0),(4,0)):
            for sign in (1,-1):
                p=m.probe('ink',24,360+sign*.6*d,144+sign*.8*d)
                self.assertAlmostEqual(p['ink'],alpha)
                for v in m.shade(p,lambda u,v:[1.,1.,1.]):
                    self.assertAlmostEqual(v,1-alpha)
        black=m.probe('all',24,240,234)
        self.assertGreater(black['blur'],0)
        self.assertEqual(m.shade(black,lambda u,v:[1.,1.,1.]),[0.]*3)

    def test_seven_regions_and_no_texture_wrap(self):
        witnesses=[(50,50),(390,150),(410,10),(630,10),(30,350),(370,350),(670,230)]
        regions=[]
        for x,y in witnesses:
            p=m.probe('shards',24,x,y)
            self.assertFalse(p['clamped'] or p['ink'])
            self.assertGreater(min(map(abs,p['distances'])),20)
            regions.append(p['part'])
        self.assertEqual(regions,[0,1,2,3,4,5,7])
        self.assertEqual(regions,m.report()['visibleRegions'])
        for x in (.5,719.5):
            for y in (.5,359.5):
                p=m.probe('all',24,x,y)
                self.assertTrue(p['clamped'])
                self.assertEqual(p['read'][0],x)
                self.assertTrue(all(.5<=u<=719.5 and .5<=v<=359.5 for u,v,w in m.taps(p)))

    def test_focus_mask_conserves_uniform_colour(self):
        for radius,blur in ((0,0),(54,0),(90,6),(126,12),(300,12)):
            p=m.probe('focus',24,360+radius,144)
            self.assertEqual(p['blur'],blur)
            self.assertEqual(len(m.taps(p)),9 if blur else 1)
            self.assertEqual(sum(w for x,y,w in m.taps(p)),1.)
            for a,b in zip(m.shade(p,lambda x,y:m.COLOUR),m.COLOUR):
                self.assertAlmostEqual(a,b)
            def point(x,y):
                return [float((x,y)==(360+radius,144))]*3
            self.assertEqual(m.shade(p,point),[.25 if blur else 1.]*3)

    def test_timing_and_json(self):
        for t,name in ((0,'clean'),(24,'mono'),(132,'all'),(156,'all'),(180,'clean')):
            self.assertEqual(m.controls('sequence',t),m.controls(name,24))
        for t,key in ((24,'lens'),(48,'lower'),(60,'upper'),(72,'ink'),(84,'more'),(108,'focus')):
            self.assertEqual(m.controls('sequence',t)[key],0.)
            self.assertGreater(m.controls('sequence',t+1)[key],0.)
        for x,y in ((.5,.5),(360,144),(414,144),(719.5,359.5)):
            self.assertEqual(m.probe('sequence',180,x,y),m.probe('clean',0,x,y))
        for v in (m.geometry(),m.frame('sequence',68),m.report()):
            self.assertEqual(v,json.loads(json.dumps(v,allow_nan=False)))
        g=m.geometry()
        g['vertices'][0][0]=99
        self.assertNotEqual(m.geometry(),g)

    def test_unsupported_inputs(self):
        for args in (('none',24),('clean',-1),('all',True),('focus',181),('mono',1.5)):
            with self.assertRaises(ValueError):
                m.frame(*args)
        for q in ((0,0),(720,1),(5,360),(math.nan,2)):
            with self.assertRaises(ValueError):
                m.probe('clean',0,*q)
        with self.assertRaises(ValueError):
            m.camera('not-a-view')
        with self.assertRaises(ValueError):
            m.project([0.,0.,-10.])
        with self.assertRaises(ValueError):
            m.shade(m.probe('clean',1,1,1),lambda u,v:[1.,1.,math.nan])


if __name__=='__main__':
    unittest.main()
