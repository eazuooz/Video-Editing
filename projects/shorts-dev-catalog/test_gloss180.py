"""No media or engine. Closed-form checks of the gloss and card bench."""
from itertools import product
import json
import math
import unittest

import gloss180 as g


class Gloss(unittest.TestCase):
    def test_same_sphere_and_distinct_layers(self):
        p=[g.probe(c,60,0.,.5) for c in g.CASES]
        for r in p:
            self.assertEqual(r['eye'],[0.,.5,-6.])
            self.assertEqual(r['point'],p[0]['point'])
            self.assertEqual(r['normal'],r['point'])
            self.assertAlmostEqual(math.hypot(*r['point']),1)
            for i,x in enumerate(r['rgb']):
                self.assertAlmostEqual(x,sum(r[k][i] for k in ('diffuse','specular','environment')))
        paint,phong,studio=p[:3]
        self.assertEqual(paint['diffuse'],phong['diffuse'])
        self.assertEqual(paint['specular'],[0.]*3)
        self.assertEqual(phong['specular'],studio['specular'])
        self.assertEqual(phong['environment'],[0.]*3)
        self.assertGreater(min(studio['environment']),0)
        self.assertIsNone(g.probe('paint',0,1.,.001))
        self.assertEqual(g.surface(1.,0.),[1.,0.,0.])

    def test_moving_directional_light(self):
        for t in range(121):
            phi=math.radians(t-60)
            x=math.sin(phi/2)
            a=g.probe('phong',t,x,0.)
            l=g.frame('phong',t)['light']
            self.assertLess(math.dist(a['reflected'],l),1e-12)
            self.assertLess(math.dist(g.reflect([-v for v in l],a['normal']),g.VIEW),1e-12)
            self.assertAlmostEqual(a['specular'][0],.8)
            for dx in (-.01,.01):
                self.assertLess(g.probe('phong',t,x+dx,0.)['specular'][0],.8)
            for case in ('plastic','metal','rough'):
                self.assertEqual(g.frame(case,t)['light'],l)
                self.assertEqual(g.frame(case,t)['roughness'],.69 if case=='rough' else .36)
        self.assertEqual(g.report()['phongX'],[-.5,0.,.5])

    def test_material_separates_tint_from_roughness(self):
        p,m,r=[g.probe(c,60,0.,0.) for c in ('plastic','metal','rough')]
        for i,c in enumerate(g.BASE):
            self.assertAlmostEqual(p['diffuse'][i],.96*c/math.pi)
            self.assertAlmostEqual(p['specular'][i],.04/(4*math.pi*g.SMOOTH**4))
            self.assertEqual(m['diffuse'][i],0.)
            self.assertEqual(r['diffuse'][i],0.)
            self.assertAlmostEqual(m['specular'][i],c/(4*math.pi*g.SMOOTH**4))
            self.assertAlmostEqual(r['specular'][i],c/(4*math.pi*g.ROUGH**4))
        self.assertGreater(m['specular'][0],1.)  # scene linear, no display clipping
        self.assertGreater(m['specular'][0],r['specular'][0])
        self.assertLess(g.probe('metal',60,.45,0.)['specular'][0],
                        g.probe('rough',60,.45,0.)['specular'][0])
        self.assertEqual(g.direct([1,0,0],g.VIEW,True,.5),([0.]*3,[0.]*3))
        self.assertEqual(g.direct(g.VIEW,g.INCOMING,False,.5),([0.]*3,[0.]*3))

    def test_full_width_at_half_maximum(self):
        lobes=g.report()['lobes']
        # For a Phong exponent of 32 the reflected ray turns twice as far.
        exact=2*math.sin(math.acos(.5**(1/32))/2)
        self.assertAlmostEqual(lobes['phong']['width'],exact,places=6)
        self.assertEqual(lobes['metal']['width'],lobes['plastic']['width'])
        self.assertGreater(lobes['rough']['width'],4*lobes['metal']['width'])
        for case,values in lobes.items():
            half=values['peakRed']/2
            for sign in (-1,1):
                x=sign*values['width']/2
                self.assertGreater(g.probe(case,60,x*.999,0.)['specular'][0],half)
                self.assertLess(g.probe(case,60,x*1.001,0.)['specular'][0],half)

    def test_exact_bounce_and_finite_edges(self):
        r=g.probe('trace',60,0.,.5)
        self.assertLess(math.dist(r['reflected'],[0.,math.sqrt(3)/2,-.5]),1e-12)
        self.assertLess(math.dist(r['intersection']['point'],[0.,2*math.sqrt(3)-1,-2.]),1e-12)
        panel=g.card(0.,0.)
        def shoot(x,y,z=-1.,d=(0,0,-1)):
            return g.intersect([x,y,z],d,panel)
        for sx,sy in product((-1,1),repeat=2):
            x,y=sx*1.4,2.35+sy*1.1
            self.assertTrue(shoot(x,y)['hit'])
            self.assertEqual(shoot(x*1.00001,y)['reason'],'outside')
            self.assertEqual(shoot(x,y+sy*.00001)['reason'],'outside')
        self.assertEqual(shoot(0,2.,-3.)['reason'],'behind')
        self.assertEqual(shoot(0,2.,-2.)['reason'],'behind')
        self.assertEqual(shoot(0,2.,d=(1,0,0))['reason'],'parallel')
        self.assertAlmostEqual(shoot(0,2.,d=(0,0,-10))['distance'],1.)

    def test_mirror_visibility_changes_with_translation(self):
        positions=[]
        for t in range(121):
            a=g.frame('trace',t)
            b=g.frame('frozen',t)
            self.assertEqual(a['card'],b['card'])
            self.assertEqual(b['sampled'],g.card(-2.8,0.))
            positions.append(g.image_point(a['sampled']['center'])[0])
            r=g.probe('trace',t,0.,.5)
            self.assertEqual(r['intersection']['hit'],30<=t<=90)
            self.assertEqual(r['rgb']==list(g.RED),30<=t<=90)
            self.assertFalse(g.probe('frozen',t,0.,.5)['intersection']['hit'])
        self.assertTrue(all(a<b for a,b in zip(positions,positions[1:])))
        self.assertAlmostEqual(positions[0],-positions[-1])
        self.assertEqual(positions[60],0.)
        self.assertEqual(g.report()['redTicks'],61)

    def test_invert_projection_and_rotating_card(self):
        for case,t in product(('trace','turn'),range(121)):
            panel=g.frame(case,t)['card']
            for key in ('right','up'):
                self.assertAlmostEqual(g.dot(panel['normal'],panel[key]),0)
            for u,v in ((0,0),(-1.4,1.1),(1.4,-1.1)):
                target=[c+u*r+v*h for c,r,h in zip(panel['center'],panel['right'],panel['up'])]
                self.assertGreater(target[1],1)  # never masks the primary view
                x,y=g.image_point(target)
                r=g.probe(case,t,x,y)
                hit=r['intersection']
                self.assertTrue(hit['hit'])
                self.assertLess(math.dist(hit['point'],target),1e-10)
                self.assertLess(math.dist(hit['uv'],[u,v]),1e-10)
                self.assertGreater(g.dot(r['reflected'],r['normal']),0)
                self.assertAlmostEqual(math.hypot(*r['reflected']),1)
                self.assertEqual(r['rgb'],list(g.RED))
        self.assertEqual(g.report()['turnHit'],[False,False,True])
        self.assertEqual(g.image_point([0,0,-2]),[0.,0.])

    def test_json_is_reusable_and_unshared(self):
        for x in [g.report(),*(g.frame(c,60) for c in g.CASES),g.probe('turn',37,.3,.5)]:
            self.assertEqual(x,json.loads(json.dumps(x,allow_nan=False)))
        r=g.report()
        r['redAt'][0]=14
        self.assertEqual(g.report()['redAt'][0],0.)
        self.assertEqual(g.report()['ticks'],[0,60,120])

    def test_invalid_inputs(self):
        for args in (('other',0),('turn',-1),('trace',121),('paint',False),('studio',2.5)):
            with self.assertRaises(ValueError):
                g.frame(*args)
        for call,args in ((g.reflect,([0,0,0],g.VIEW)),(g.card,(0,45)),
                          (g.image_point,([0,0,1],)),(g.surface,(math.nan,0)),
                          (g.lobe,('paint',)),(g.direct,(g.VIEW,g.VIEW,False,0.))):
            with self.assertRaises(ValueError):
                call(*args)


if __name__=='__main__':
    unittest.main()
