"""CPU-only tests of continuous separation, wall bounds and reproducible tracks."""
import json
from math import dist, sqrt
import unittest

import aisle128 as m


class Aisle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = m.report()

    def test_closest_during_a_step(self):
        a,b = (0.,-1.),(0.,1.)
        va,vb = (0.,2.),(0.,-2.)
        self.assertEqual(m.closest(a,b,va,vb),(.5,0.))
        self.assertEqual(m.closest(a,b,va,vb,.25),(.25,1.))
        self.assertEqual(m.closest(a,b,vb,va),(0.,2.))
        self.assertEqual(m.closest(a,b,va,va),(0.,2.))
        self.assertEqual(m.closest(a,b,va,vb,0),(0.,2.))
        self.assertEqual(m.closest(a,a,va,vb),(0.,0.))
        # Closest approach is strictly between adjacent 60 Hz frames.
        t,d = m.closest((0,0),(-1,.6),(0,0),(120,0),1/60)
        self.assertAlmostEqual(t,1/120)
        self.assertEqual(d,.6)
        self.assertEqual(m.closest((1,0),(0,.6),(9,2),(129,2),1/60),(t,d))

    def test_projection_and_contacts(self):
        for start in (-2.,-.3,0.,.5,2.):
            for v in (-3.,0.,1.):
                t,d = m.closest((0,0),(start,.7),(0,0),(v,0))
                self.assertTrue(0<=t<=1)
                self.assertAlmostEqual(d,dist((0,0),(start+t*v,.7)))
                for k in range(61):
                    self.assertLessEqual(d,dist((0,0),(start+k*v/60,.7))+1e-12)
        # Grazing at a half-frame and later overlap still count as one pair.
        path = [(0,((0,0),(-1,.6))),(1,((0,0),(1,.6))),(2,((0,0),(-1,0)))]
        p = m._measure(path[:2],m.HEADINGS[:2],1.)
        self.assertEqual((p['contactPairs'],p['closestTick'],p['edgeGap']),(1,.5,0.))
        self.assertEqual(m._measure(path,m.HEADINGS[:2],1.)['contactPairs'],1)

    def test_unsafe_forecast_and_independent_stop(self):
        f = self.data['straightForecast']
        self.assertFalse(f['endpointContact'])
        self.assertTrue(f['contact'])
        self.assertEqual((f['closestTick'],f['closestSeconds'],f['endpointDistance']),(30,.5,2.))
        self.assertEqual(m.forecast_frame(60),tuple(reversed(m.forecast_frame(0))))
        self.assertEqual(dist(*m.forecast_frame(30)),0.)
        self.assertEqual(m.pair_frame(20,'straight'),m.pair_frame(120,'straight'))
        self.assertGreater(dist(*m.pair_frame(30,'straight')),2*m.RADIUS)
        self.assertEqual(self.data['pairs']['straight']['clearPasses'],0)

    def test_share_the_shift(self):
        p = self.data['pairs']['right']
        self.assertEqual((p['finishTick'],p['clearPasses'],p['contactPairs']),(60,2,0))
        self.assertEqual((p['minCentreDistance'],p['edgeGap'],p['wallGap']),(1.,.4,.1))
        self.assertEqual(m.pair_frame(0),m.forecast_frame(0))
        a,b = m.pair_frame(30)
        self.assertAlmostEqual(a[0],.5)
        self.assertAlmostEqual(b[0],-.5)
        self.assertAlmostEqual(a[1],b[1])
        self.assertEqual(m.pair_frame(60),m.forecast_frame(60))
        aisle = self.data['aisle']
        self.assertEqual(2*aisle['eachShifts'],aisle['requestedSideGap'])
        self.assertLess(aisle['oneSideRoom'],aisle['requestedSideGap'])

    def test_wall_limit_and_mirroring(self):
        for k in range(121):
            for rule,width in [('screen',1.8),('right',1.8),('right',1.),('right',.6)]:
                a,b = m.pair_frame(k,rule,width)
                self.assertGreater(dist(a,b),.6)
                self.assertLessEqual(max(abs(a[0]),abs(b[0]))+.3,width/2+1e-10)
                self.assertAlmostEqual(a[0],b[0] if rule=='screen' else -b[0])
        turns = [round(m.pair_frame(k,'screen')[0][0],5) for k in (15,45,75,105)]
        self.assertEqual(turns,[.5,-.5,.5,-.5])
        self.assertEqual(self.data['pairs']['screen']['clearPasses'],0)
        self.assertEqual(self.data['pairs']['narrow']['maxSide'],.2)
        self.assertEqual(self.data['aisle']['narrowMaxCentreGap'],.4)
        self.assertEqual(m.pair_trial(width=1.2)['clearPasses'],0)  # Touching counts.
        self.assertEqual(m.pair_trial(width=1.21)['clearPasses'],2)

    def test_four_groups(self):
        a,b,c = (self.data['crossings'][key] for key in ('straight','right','late'))
        # Opposing files meet in 2*12*12 pairs. Four perpendicular combinations
        # each meet only the twelve aligned ranks when there is no sidestep.
        self.assertEqual(a['contactPairs'],2*12*12+4*12)
        self.assertEqual(b['contactPairs'],0)
        self.assertEqual(c['contactPairs'],2*12+2*11)
        self.assertEqual([r['clearPasses'] for r in (a,b,c)],[0,48,0])
        self.assertEqual([r['reached'] for r in (a,b,c)],[48]*3)
        self.assertAlmostEqual(b['minCentreDistance'],1/sqrt(2))
        self.assertAlmostEqual(c['minCentreDistance'],(.5+.5-2*.1)/sqrt(2))
        self.assertEqual((b['closestTick'],c['closestTick']),(60,63))
        self.assertEqual((b['lastTick'],c['lastTick']),(780,786))
        self.assertEqual(len(set(m.crossing_frame(0))),48)
        for r in (a,b,c):
            points = m.crossing_frame(int(r['closestTick']),r['rule'],r['delayTicks'])
            i,j = r['closestIds']
            self.assertAlmostEqual(dist(points[i],points[j]),r['minCentreDistance'])

    def test_segment_replay_matches_every_tick(self):
        # Continuous pair tests use these long segments. Validate the complete
        # track between vertices at 60 Hz, including both delayed start edges.
        for r in self.data['crossings'].values():
            def at(k):
                return m.crossing_frame(k,r['rule'],r['delayTicks'])
            for lo,hi in zip(r['breaks'],r['breaks'][1:]):
                start,end = at(lo),at(hi)
                for k in range(lo,hi+1):
                    u = (k-lo)/(hi-lo)
                    points = at(k)
                    self.assertEqual(len(points),48)
                    for (x,z),(a,b),(p,q) in zip(start,end,points,strict=True):
                        self.assertAlmostEqual(p,x+(a-x)*u)
                        self.assertAlmostEqual(q,z+(b-z)*u)

    def test_json_and_scope(self):
        self.assertEqual(self.data,json.loads(json.dumps(self.data,allow_nan=False)))
        self.assertEqual(self.data,m.report())
        for flag in ('measuredTime','gameInternals','generalGuarantee'):
            self.assertFalse(self.data[flag])

    def test_invalid_inputs(self):
        for t in (-1,True,120.1,121):
            with self.assertRaises(ValueError):
                m.pair_frame(t)
        for width in (.59,float('nan'),float('inf')):
            with self.assertRaises(ValueError):
                m.pair_frame(0,width=width)
        with self.assertRaises(ValueError):
            m.forecast_frame(61)
        with self.assertRaises(ValueError):
            m.crossing_frame(781)
        with self.assertRaises(ValueError):
            m.crossing_trial('screen')
        with self.assertRaises(ValueError):
            m.crossing_frame(0,delay=-1)
        with self.assertRaises(ValueError):
            m.closest((0,0),(0,0),(0,0),(0,0),-1)


if __name__=='__main__':
    unittest.main()
