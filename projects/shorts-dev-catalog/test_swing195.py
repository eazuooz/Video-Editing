"""Replay and edge checks for the original toy swing. No engine needed."""
import json
from math import dist, isclose, sqrt
import unittest

import swing195 as s


class Swing(unittest.TestCase):
    def test_ray_fan_and_finite_box(self):
        for depth,hits in ((1,[2,3]),(3,[])):
            c=s.box(depth)
            rays=[s.ray(depth,i) for i in s.RAYS]
            self.assertEqual([r['ray'] for r in rays if r['hit'] is not None],hits)
            for a,b in zip(rays,rays[1:]):
                self.assertAlmostEqual(dist(a['plane'],b['plane']),.30*depth)
            for r in rays:
                p=r['hit']
                if p is not None:
                    self.assertAlmostEqual(max(abs(a-b) for a,b in zip(p,c)),s.HALF)
                    self.assertAlmostEqual(p[1],2+4*p[2]/3)
                    self.assertAlmostEqual(p[0],r['ray']*.3*p[2])
        # Even at opposite depth extremes the two closest rays straddle the box.
        self.assertLess(s.SLOPE*2*3.2,2)
        self.assertGreater(s.SLOPE*3*2.8,2.4)

    def test_scores_and_visible_faces(self):
        c=s.candidates()
        self.assertEqual([p['face'] for p in c],['inner','underside','front'])
        self.assertEqual([round(p['score'],2) for p in c],[87.,85.07,85.05])
        for p in c:
            self.assertAlmostEqual(p['score'],sum(p[k] for k in ('direction','length','tilt')))
            self.assertAlmostEqual(dist(p['point'],s.box(3)),s.HALF)
            self.assertAlmostEqual(p['reach'],dist(p['point'],s.START))
        self.assertEqual(c[0]['point'],[2,6,3])
        self.assertGreater(c[1]['length'],c[0]['length'])
        self.assertGreater(c[2]['tilt'],c[0]['tilt'])

    def test_radial_constraint_and_energy(self):
        for case in s.CASES:
            for t in range(s.END+1):
                f=s.frame(case,t)
                p,v=f['position'],f['velocity']
                outward=[a-b for a,b in zip(p,f['pivot'])]
                self.assertAlmostEqual(dist(p,f['pivot']),f['length'])
                self.assertAlmostEqual(dist(p,f['latch']),f['visible'])
                self.assertAlmostEqual(sum(x*u for x,u in zip(outward,v)),0)
                self.assertGreater(f['pull'],0)
                vv=sum(x*x for x in v)
                self.assertAlmostEqual(sum(x*a for x,a in zip(outward,f['acceleration'])),-vv)
                self.assertAlmostEqual(s.G*p[1]+vv/2,s.G*s.START[1],delta=1e-7)

    def test_same_cord_different_directions(self):
        for t in range(s.END+1):
            a,b,c,d,e=[s.frame(k,t) for k in ('attached','left','straight','half','turn')]
            self.assertEqual(a['position'],e['position'])
            self.assertEqual(a['position'][1:],b['position'][1:])
            self.assertAlmostEqual(a['position'][0],-b['position'][0])
            self.assertEqual(c['position'][0],0)
            self.assertEqual(a['latch'],c['latch'])
            self.assertAlmostEqual(c['visible'],sqrt(29))
            self.assertAlmostEqual(c['length'],5)
            for f,x in zip((a,c,d),(2,0,1)):
                self.assertAlmostEqual(f['position'][0]*3,f['position'][2]*x)
        self.assertGreater(s.frame('attached',0)['acceleration'][0],0)
        self.assertEqual(s.frame('straight',0)['acceleration'][0],0)

    def test_bottom_is_not_the_next_frame(self):
        arcs=s.report()['arcs']
        for name,r in arcs.items():
            t=r['crossTick']
            self.assertGreater(s.frame(name,t-1)['angle'],0)
            self.assertLessEqual(s.frame(name,t)['angle'],0)
            self.assertEqual(r['bottom'][2],3.)
            self.assertFalse(isclose(s.frame(name,t)['position'][2],3.,abs_tol=1e-5))
        self.assertEqual(arcs['straight']['bottom'],[0,1,3])
        self.assertEqual(arcs['half']['bottom'][0],1)
        self.assertEqual(arcs['turn']['bottom'][0],2)

    def test_clearance_and_exaggeration(self):
        a,b,c=[s.report()['arcs'][k] for k in ('low','lift','excess')]
        self.assertEqual(a['latch'],b['latch'])
        self.assertEqual(a['latch'],c['latch'])
        self.assertEqual(a['firstBelow'],42)
        self.assertGreaterEqual(s.frame('low',41)['clearance'],0)
        self.assertLess(s.frame('low',42)['clearance'],0)
        self.assertEqual(b['length'],3.75)
        self.assertEqual(b['clearance'],.25)
        self.assertIsNone(b['firstBelow'])
        self.assertGreater(c['clearance'],b['clearance'])
        self.assertEqual(a['shorterPct'],0)
        self.assertGreater(c['shorterPct'],b['shorterPct'])
        self.assertGreater(c['shorterPct'],35)

    def test_inputs_and_replay(self):
        for sample in [s.report(),s.candidates(),s.ray(3,0)]+[s.frame(k,27) for k in s.CASES]:
            self.assertEqual(sample,json.loads(json.dumps(sample,allow_nan=False)))
        tampered=s.frame('straight',13)
        tampered['pivot'][0]=5
        tampered['position'][0]=5
        self.assertEqual(s.frame('straight',13)['pivot'][0],0)
        self.assertEqual(s.frame('straight',13)['position'][0],0)
        for case,t in [('turn',-1),('lift',106),('straight',True),('left',1.2),('fake',0),([],0)]:
            with self.assertRaises(ValueError):
                s.frame(case,t)
        for depth,j in ((True,0),(2,1),(3,4),(1,-4),(1,False)):
            with self.assertRaises(ValueError):
                s.ray(depth,j)


if __name__=='__main__':
    unittest.main()
