import json
import math
import unittest

import return162 as m


class Recall(unittest.TestCase):
    def test_three_distances_and_fixed_time_counterexample(self):
        for mode,expected in [('constant',[15,75,135]),('fixed',[90,90,90]),
                              ('basic',[30,90,150]),('boost',[30,90,90]),('curve',[30,90,90])]:
            self.assertEqual([m.profile(mode,d)['catchTick'] for d in m.DISTANCES],expected)
        for d in m.DISTANCES:
            self.assertAlmostEqual(m.frame('constant',d,0)['speed'],4.)
            self.assertAlmostEqual(m.frame('fixed',d,0)['speed'],d/1.5)
        self.assertLess(m.profile('boost',1)['seconds'],m.LIMIT)

    def test_short_flight_and_acceleration_to_cruise_boundary(self):
        self.assertEqual(m.profile('basic',.25)['seconds'],.25)
        self.assertEqual(m.profile('basic',.25)['arrivalSpeed'],2.)
        self.assertEqual(m.frame('basic',.25,14)['phase'],'accelerate')
        self.assertEqual(m.frame('basic',.25,15)['phase'],'caught')
        for k in range(30):
            p=m.frame('basic',9,k)
            self.assertAlmostEqual(p['speed'],8*k/60)
            self.assertAlmostEqual(9-p['z'],4*(k/60)**2)
        for k in range(30,150):
            p=m.frame('basic',9,k)
            self.assertEqual(p['phase'],'cruise')
            self.assertEqual(p['speed'],4.)
            self.assertAlmostEqual(p['z'],8-4*(k-30)/60)

    def test_strict_limit_and_accelerated_clock(self):
        for d in (1.,4.999,5.,5.001,9.):
            p=m.profile('boost',d)
            self.assertEqual(p['boosted'],d>5)
            self.assertEqual(p['seconds'],min(m.LIMIT,p['basicSeconds']))
            if d<=5:
                for k in range(91):
                    a,b=(m.frame(mode,d,k) for mode in ('basic','boost'))
                    for key in ('phase','x','z','speed','caught'):
                        self.assertEqual(a[key],b[key])
        p=m.profile('boost',9.)
        self.assertAlmostEqual(p['timeScale'],5/3)
        self.assertAlmostEqual(p['arrivalSpeed'],20/3)
        self.assertEqual(m.frame('boost',9,17)['phase'],'accelerate')
        self.assertEqual(m.frame('boost',9,18)['phase'],'cruise')
        self.assertAlmostEqual(m.frame('boost',9,18)['z'],8.)

    def test_no_early_or_repeated_catch(self):
        for mode in m.MODES:
            for d in (*m.DISTANCES,.333,0.):
                p=m.profile(mode,d)
                k=p['catchTick']
                if k:
                    self.assertLess((k-1)/m.HZ,p['seconds'])
                    self.assertGreater(m.frame(mode,d,k-1)['z'],0.)
                self.assertLessEqual(p['seconds'],k/m.HZ)
                states=[m.frame(mode,d,j) for j in range(k+3)]
                self.assertEqual([s['tick'] for s in states if s['justCaught']],[k])
                self.assertTrue(all(not s['caught'] for s in states[:k]))
                for s in states[k:]:
                    self.assertTrue(s['caught'] and not s['separated'])
                    self.assertEqual((s['x'],s['z'],s['speed']),(0.,0.,0.))
                self.assertTrue(all(a['z']>=b['z']>=0 for a,b in zip(states,states[1:])))

    def test_curve_adds_lateral_motion_but_preserves_depth_and_catch(self):
        for d in m.DISTANCES:
            n=m.profile('curve',d)['catchTick']
            length=0.
            last=m.frame('curve',d,0)
            self.assertEqual((last['x'],last['vx']),(0.,0.))
            for t in range(n+1):
                a,b=(m.frame(mode,d,t) for mode in ('boost','curve'))
                for key in ('progress','z','vz','caught','justCaught','boosted'):
                    self.assertEqual(a[key],b[key])
                self.assertEqual(a['x'],0.)
                self.assertTrue(0<=b['x']<=m.profile('curve',d)['offset']+1e-10)
                self.assertAlmostEqual(b['speed'],math.hypot(b['vx'],b['vz']))
                self.assertGreaterEqual(b['speed'],a['speed'])
                length+=math.hypot(b['x']-last['x'],b['z']-last['z'])
                last=b
            self.assertGreater(length,d)
        self.assertGreater(m.frame('curve',9,30)['vx'],0.)
        self.assertLess(m.frame('curve',9,60)['vx'],0.)

    def test_projected_disc_counts_and_json_round_trip(self):
        report=m.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        self.assertEqual([r['separatedTicks']['curve'] for r in report['rows']],[7,52,56])
        for r in report['rows']:
            self.assertEqual(r['separatedTicks']['boost'],0)
            for t in range(r['catchTicks']['curve']):
                p=m.frame('curve',r['distance'],t)
                self.assertEqual(p['separated'],abs(p['x'])>.20)

    def test_reject_unusable_states(self):
        for d in (-1,math.inf,math.nan,True):
            with self.assertRaises(ValueError):
                m.profile('basic',d)
        for t in (-1,True,.25):
            with self.assertRaises(ValueError):
                m.frame('curve',5,t)
        with self.assertRaises(ValueError):
            m.frame('unknown',5,0)


if __name__=='__main__':
    unittest.main()
