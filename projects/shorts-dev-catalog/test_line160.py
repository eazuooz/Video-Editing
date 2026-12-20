import json
import math
import unittest

import line160 as m


class CampingLine(unittest.TestCase):
    def test_same_start_and_gravity_prediction(self):
        for case in m.CASES:
            start=m.frame(case,0)
            self.assertEqual(len(start['points']),13)
            self.assertEqual(start['length'],3.)
            self.assertEqual(start['maxError'],0.)
            self.assertEqual(start['points'],m.frame('gravity',0)['points'])
        a,b=m.frame('gravity',1),m.frame('gravity',2)
        g=m.G/m.HZ**2
        for p,q in zip(a['points'][1:],b['points'][1:]):
            self.assertAlmostEqual(m.PIN[1]-p[1],g)
            self.assertAlmostEqual(m.PIN[1]-q[1],(2+m.KEEP)*g)
        self.assertAlmostEqual(m.frame('gravity',24)['length'],3.4978759365)

    def test_tension_compression_and_coincident_points(self):
        for x in (0.,.14,.25,.36):
            a,b=m.spacing((0.,0.),(x,0.))
            self.assertAlmostEqual(math.dist(a,b),.25)
            self.assertAlmostEqual(a[0]+b[0],x)
            a,b=m.spacing((0.,0.),(x,0.),fixed=True)
            self.assertEqual(a,(0.,0.))
            self.assertAlmostEqual(b[0],.25)
        self.assertEqual(m.spacing((0.,0.),(.5,0.)),((.125,0.),(.375,0.)))
        self.assertEqual(m.spacing((0.,0.),(.125,0.)),((-.0625,0.),(.1875,0.)))

    def test_capsule_midpoint_misses_knot_test(self):
        x,y=m.RAIL
        a,b=(x-.125,y+.30),(x+.125,y+.30)
        r=m.metrics([a,b])
        self.assertEqual(r['knotPenetration'],0)
        self.assertAlmostEqual(r['penetration'],.02)
        self.assertAlmostEqual(r['fraction'],.5)
        c,d=m.outside(a,b)
        self.assertAlmostEqual(math.dist(c,d),m.STEP)
        self.assertAlmostEqual(m.metrics([c,d])['gap'],0)
        self.assertEqual(m.nearest((x+1,y),(x+2,y))[0],0.)
        self.assertEqual(m.nearest((x+2,y),(x+1,y))[0],1.)

    def test_axis_and_pin_cases(self):
        x,y=m.RAIL
        for a,b in [((x-.125,y),(x+.125,y)),((x,y+.125),(x,y-.125)),(m.RAIL,m.RAIL)]:
            c,d=m.outside(a,b)
            self.assertAlmostEqual(m.metrics([c,d])['penetration'],0.)
        with self.assertRaises(ValueError):
            m.outside(m.RAIL,(x+1,y),fixed=True)
        a,b=(x-.10,y+1),(x+.10,y+1)
        self.assertEqual(m.outside(a,b,True),(a,b))

    def test_a_contact_correction_can_break_spacing_and_vice_versa(self):
        initial,push,restore=[m.corner(i) for i in range(3)]
        self.assertEqual(initial['action'],'start')
        self.assertEqual(push['action'],'outside')
        self.assertEqual(restore['action'],'spacing')
        self.assertAlmostEqual(initial['length'],.25)
        self.assertAlmostEqual(initial['penetration'],.08)
        self.assertAlmostEqual(push['length'],math.hypot(.15,.12))
        self.assertAlmostEqual(push['penetration'],0.)
        self.assertAlmostEqual(restore['length'],.25)
        self.assertAlmostEqual(restore['penetration'],.0325944871)
        for i in range(1,2*m.PASSES+1):
            r=m.corner(i)
            self.assertEqual(r['points'][0],initial['points'][0])
            self.assertAlmostEqual(r['penetration' if i%2 else 'maxError'],0.)
        self.assertLess(m.corner(8)['penetration'],.000060)
        self.assertLess(m.corner(32)['penetration'],1e-12)

    def test_first_approach_and_partial_constraints(self):
        for t in range(18):
            self.assertEqual(m.frame('alternate',t)['points'],m.frame('length',t)['points'])
        self.assertGreater(m.frame('length',17)['gap'],0)
        self.assertLess(m.frame('length',18)['gap'],0)
        self.assertAlmostEqual(m.frame('alternate',18)['gap'],0.,places=7)
        self.assertGreater(m.frame('length',24)['penetration'],.31)
        self.assertGreater(m.frame('contact',24)['length'],3.8)
        knots=m.frame('knots',24)
        self.assertAlmostEqual(knots['knotPenetration'],0.)
        self.assertAlmostEqual(knots['penetration'],.0255549926)
        one,many=[m.frame(k,60) for k in ('one','alternate')]
        self.assertGreater(one['maxError'],.05)
        self.assertLess(many['maxError'],.002)
        self.assertLess(many['penetration'],one['penetration'])

    def test_pin_and_true_contact_are_measured_for_every_sample(self):
        for case in m.CASES:
            for t in range(m.END+1):
                r=m.frame(case,t)
                self.assertEqual(r['points'][0],list(m.PIN))
                self.assertAlmostEqual(r['length'],math.fsum(math.dist(a,b) for a,b
                    in zip(r['points'],r['points'][1:])))
                a,b=r['points'][r['link']:r['link']+2]
                p=[u+(v-u)*r['fraction'] for u,v in zip(a,b)]
                self.assertAlmostEqual(math.dist(p,r['nearest']),0.)
                self.assertAlmostEqual(math.dist(p,m.RAIL)-m.CLEAR,r['gap'])
                if case=='alternate':
                    self.assertLess(r['penetration'],1e-7)
                    self.assertLess(r['maxError'],.0034)
        end=m.frame('alternate',m.END)
        self.assertGreater(end['points'][-1][0],m.RAIL[0])
        self.assertLess(end['points'][-1][1],m.RAIL[1]-m.CLEAR)
        self.assertAlmostEqual(end['gap'],0.)

    def test_repeatable_seek_json_and_invalid_inputs(self):
        first=m.report()
        self.assertEqual(first,json.loads(json.dumps(first,allow_nan=False)))
        self.assertEqual(first['firstNearTick'],18)
        m.frame('alternate',10)['points'][0][1]=0.
        m._track.cache_clear()
        self.assertEqual(first,m.report())
        for t in (True,-1,2.5,m.END+1):
            with self.assertRaises(ValueError):
                m.frame('length',t)
        for k in (-1,True,33):
            with self.assertRaises(ValueError):
                m.corner(k)
        with self.assertRaises(ValueError):
            m.frame('unknown',0)
        with self.assertRaises(ValueError):
            m.metrics([m.PIN])


if __name__=='__main__':
    unittest.main()
