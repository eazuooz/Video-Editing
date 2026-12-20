"""Numerical and topological checks, no display or collision engine required."""
from collections import Counter
import json
import math
import unittest

import card200 as c


class Cutout(unittest.TestCase):
    def test_forced_perspective(self):
        for t in range(61):
            p=c.frame('perspective',t)
            self.assertEqual(p['projectedWidthsCm'],[40,40])
            self.assertAlmostEqual(p['separationCm'],t/3)
        self.assertEqual(c.frame('perspective',60)['projectedCentersCm'],[-30,-10])

    def test_near_far_and_flared_sides(self):
        self.assertEqual(c.span(c.STONE,0,-15),(60,350))
        self.assertEqual(c.span(c.CARD,0,-15),(100,300))
        self.assertEqual(c.span(c.CARD,50,-15),(100,300))
        self.assertEqual(c.span(c.CARD,100,-15),(200,300))
        self.assertIsNone(c.span(c.CARD,151,-15))
        self.assertIsNone(c.span(c.CARD,0,-21))
        self.assertEqual(c.volume(c.CARD),(100+300)/2*200*10)
        self.assertEqual([c.frame('source',t)['volumeCm3'] for t in (0,15,30,45,60,90)],
                         [928000,800000,640000,520000,400000,400000])
        self.assertEqual(c.frame('source',89)['planeCount'],5)
        self.assertEqual(c.frame('source',90)['planeCount'],6)

    def test_every_cut_is_closed_and_outward(self):
        solids=[c.STONE,c.CARD,*c.BANKS,c.TRAY,*c.BARS,*c.OPEN]
        for solid in (c.STONE,*c.BARS):
            inner,outer=c.carve(solid)
            solids.extend(outer)
            if inner:
                solids.append(inner)
            self.assertEqual(c.volume(solid),sum(c.volume(p) for p in outer)+
                             (c.volume(inner) if inner else 0))
        for s in solids:
            vertices=c.vertices(s)
            center=c._center(vertices)
            edges=Counter()
            for face in c.faces(s):
                a,b,d=[vertices[k] for k in face[:3]]
                n=c._cross(c._sub(b,a),c._sub(d,a))
                self.assertGreater(c._dot(n,c._sub(a,center)),0)
                for u,v in zip(face,face[1:]+face[:1]):
                    edges[u,v]+=1
            self.assertTrue(all(n==1 and edges[v,u]==1 for (u,v),n in edges.items()))
            self.assertEqual(len(vertices)-len(edges)//2+len(c.faces(s)),2)
            self.assertGreater(c.volume(s),0)

    def test_touch_and_outside(self):
        near=c.box(-1,1,-1,1,50,100)
        far=c.box(-1,1,-1,1,300,310)
        for s in (near,far,c.BANKS[0],c.BANKS[1],c.TRAY):
            self.assertIsNone(c.carve(s)[0])
            self.assertAlmostEqual(sum(c.volume(q) for q in c.carve(s)[1]),c.volume(s))
        self.assertEqual(c.carve(c.CARD),(c.CARD,()))

    def test_sky_carves_only_the_crossing_sections(self):
        self.assertEqual(len(c.OPEN),8)
        self.assertEqual(sum(c.volume(s) for s in c.BARS)-sum(c.volume(s) for s in c.OPEN),36000)
        for x in (-120,120):
            self.assertTrue(any(c.span(s,x,0) for s in c.OPEN))
        for x in (-60,0,60):
            self.assertFalse(any(c.span(s,x,0) for s in c.OPEN))
            for y in (-75,75):
                self.assertTrue(any(c.span(s,x,y) for s in c.OPEN))
        self.assertEqual(c.frame('sky',29)['barPieces'],5)
        self.assertFalse(c.frame('sky',29)['openCenter'])
        self.assertTrue(c.frame('sky',30)['openCenter'])
        self.assertEqual(c.frame('sky',60)['deckEndCm'],100)

    def test_translation_and_frozen_donor(self):
        source=c.geometry('cut6')[0]
        copied=next(m for m in c.geometry('joined') if m['kind']=='bridge')
        self.assertEqual([[x+c.SHIFT,y,z] for x,y,z in source['xyzCm']],copied['xyzCm'])
        self.assertEqual(source['faces'],copied['faces'])
        copied['xyzCm'][0][0]=1000
        source['faces'].clear()
        self.assertEqual(len(c.geometry('cut6')[0]['faces']),6)
        self.assertEqual(c.volume(c.STONE),928000)

    def test_order_and_sweep_contact(self):
        self.assertEqual(c.frame('bridge',59)['deckEndCm'],100)
        self.assertEqual(c.frame('bridge',60)['deckEndCm'],400)
        self.assertEqual(c.frame('late',59)['deckEndCm'],400)
        self.assertEqual(c.frame('late',60)['deckEndCm'],100)
        self.assertEqual(c.frame('skip',167)['ball']['status'],'rolling')
        stop=c.frame('skip',168)['ball']
        self.assertEqual(stop['xyzCm'],[500,0,185])
        self.assertEqual(stop['status'],'blocked')
        self.assertEqual(c.frame('skip',250)['ball'],stop)
        self.assertEqual(c.frame('bridge',249)['ball']['status'],'rolling')
        self.assertEqual(c.frame('bridge',250)['ball']['status'],'across')
        for t in range(90,251):
            ball=c.frame('bridge',t)['ball']
            self.assertEqual(ball['xyzCm'],[500,0,30+2*(t-90)])
            self.assertAlmostEqual(math.radians(ball['rotationDeg'])*10,2*(t-90))

    def test_gap_and_tray(self):
        for mode in ('sky','flat','late'):
            self.assertEqual(c.frame(mode,125)['ball']['status'],'rolling')
            self.assertEqual(c.frame(mode,126)['ball']['status'],'falling')
            for t in range(126,156):
                _,y,z=c.frame(mode,t)['ball']['xyzCm']
                self.assertAlmostEqual(y,-500*((t-125)/60)**2)
                self.assertGreater(math.hypot(z-100,y+10),10)
                self.assertLess(z+10,195)
            f=c.frame(mode,155)['ball']
            self.assertEqual(f['status'],'caught')
            self.assertEqual(f['xyzCm'],[500,-125,160])
            self.assertEqual(c.frame(mode,250)['ball'],f)

    def test_bad_arguments_and_json(self):
        for args in [('unknown',10),('skip',251),('bridge',True),('source',-1)]:
            self.assertRaises(ValueError,c.frame,*args)
        self.assertRaises(ValueError,c.geometry,'cut7')
        self.assertRaises(ValueError,c.box,2,1,2,3,4,5)
        for data in [c.report(),c.geometry('joined')]+[c.frame(case,60) for case in c.CASES]:
            self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))


if __name__=='__main__':
    unittest.main()
