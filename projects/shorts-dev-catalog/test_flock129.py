"""Numeric checks only. No renderer or timing benchmark."""
import json
from math import dist, hypot
import unittest

import flock129 as m


class Flock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = m.report()

    def test_pair_comparisons(self):
        pairs = self.doc['pairs']
        for rule,key,start,end in [('separation','minDistance',.5,.923595),
                                   ('alignment','maxHeadingGap',60,12.513846),
                                   ('cohesion','minDistance',1.8,1.304760)]:
            run = m.trajectory(rule)
            off = m.trajectory(rule,rules=())
            self.assertEqual(run[0],off[0])
            self.assertEqual(len(run),31)
            self.assertEqual(pairs[rule]['start'][key],start)
            self.assertEqual(pairs[rule]['off'][key],start)
            self.assertAlmostEqual(pairs[rule]['on'][key],end,places=6)
        self.assertGreater(dist(*(p[:2] for p in m.trajectory('separation',90)[-1])),m.SIGHT)
        self.assertLess(dist(*(p[:2] for p in m.trajectory('cohesion',60)[-1])),.05)

    def test_velocity_projection_and_simultaneity(self):
        for name in ('turn','combined','target'):
            track = m.trajectory(name)
            for a,b in zip(track,track[1:]):
                for p,q in zip(a,b,strict=True):
                    self.assertAlmostEqual(hypot(*q[2:]),2.)
                    self.assertAlmostEqual(dist(p[:2],q[:2]),2/60)
            self.assertEqual(track,m.trajectory(name,use_grid=False))
        rows = m.initial('combined')
        normal = m.step(rows)
        reversed_rows = m.step(rows[::-1])[::-1]
        for p,q in zip(normal,reversed_rows):
            self.assertLess(dist(p,q),1e-12)

    def test_relay_is_local_without_a_leader(self):
        track = m.trajectory('turn')
        self.assertEqual(self.doc['turn']['initialNeighbours'],[[1],[0,2],[1,3],[2,4],[3]])
        self.assertEqual(self.doc['turn']['firstOverOneDegree'],[2,15,31])
        for i,edge in zip((2,3,4),(2,15,31)):
            self.assertTrue(all(m.bearing(r[i])<=1 for r in track[:edge]))
            self.assertGreater(m.bearing(track[edge][i]),1)
            # No information travels two initial edges within one update.
            self.assertEqual(m.bearing(track[i-2][i]),0)
            self.assertGreater(m.bearing(track[i-1][i]),0)
        self.assertTrue(all(23.5<m.bearing(p)<24.5 for p in track[240]))
        self.assertLess(m.bearing(track[20][0]),60)
        isolated = m.trajectory('isolated')
        for rows in isolated:
            self.assertFalse(m.neighbours(rows,4)[1])
            self.assertEqual(m.bearing(rows[4]),0.)

    def test_four_vectors(self):
        rows = m.initial('arrows')
        ids = m.neighbours(rows,0)[1]
        self.assertEqual(ids,[1,2])
        q = m.requests(rows,0,ids,(3.,4.))
        for rule,expected in [('separation',(-1,0)),('alignment',(0,-2)),
                              ('cohesion',(0,2.5)),('goal',(1.2,-.4))]:
            self.assertLess(dist(q[rule],expected),1e-12)
        used = m.contributions(q,m.ORDER)
        self.assertAlmostEqual(sum(hypot(*v) for v in used.values()),m.BUDGET)
        self.assertEqual(used['separation'],(-1.,0.))
        self.assertAlmostEqual(hypot(*used['goal']),1.)
        self.assertEqual(used['alignment'],m.ZERO)
        self.assertEqual(used['cohesion'],m.ZERO)
        self.assertEqual(m.step(rows,m.ORDER,goal=(3.,4.))[0],
                         m.step(rows[:3],m.ORDER,goal=(3.,4.))[0])

    def test_budget_and_cancellation(self):
        v = m.requests(m.initial('balance'),0,[1])
        self.assertEqual(v['separation'],(-2.,0.))
        self.assertEqual(v['cohesion'],(2.,0.))
        self.assertEqual(m.combine(v,method='sum'),(0.,0.))
        self.assertEqual(m.combine(v),(-2.,0.))
        self.assertEqual(self.doc['balance']['sum']['end']['minDistance'],.5)
        self.assertAlmostEqual(self.doc['balance']['priority']['end']['minDistance'],.857310,places=6)
        for rule in ('priority','sum'):
            for rows in m.trajectory('target',method=rule)[::9]:
                for i in range(len(rows)):
                    _,ids = m.neighbours(rows,i)
                    result = m.combine(m.requests(rows,i,ids,(4.,9.)),m.ORDER,rule)
                    self.assertLessEqual(hypot(*result),m.BUDGET+1e-12)

    def test_same_formation_distinct_effects(self):
        comparison = self.doc['comparisons']
        off = comparison['off'][-1]
        combined = comparison['combined'][-1]
        aligned = comparison['alignment'][-1]
        self.assertEqual(combined['tick'],240)
        self.assertAlmostEqual(off['maxDistance'],6.742803)
        self.assertAlmostEqual(combined['maxDistance'],2.694265)
        self.assertLess(combined['maxHeadingGap'],off['maxHeadingGap'])
        self.assertLess(aligned['maxHeadingGap'],combined['maxHeadingGap'])
        self.assertGreater(aligned['maxDistance'],combined['maxDistance'])
        self.assertEqual(m.initial('combined'),m.initial('target'))
        self.assertNotEqual(combined,comparison['target'][-1])

    def test_grid_and_boundary(self):
        doc = self.doc['grid']
        self.assertEqual((doc['count'],doc['focus'],doc['others']),(49,24,48))
        self.assertEqual(len(doc['candidates']),15)
        self.assertEqual(doc['neighbours'],[17,23,25,31])
        self.assertEqual((doc['allTests'],doc['localTests'],doc['directedHits']),(49*48,480,7*6*4))
        rows = tuple(m.bird(x,z) for x in (-4.,-2.01,-2.,0.,2.,2.01,4.) for z in (-2.,0.,2.))
        cells = m.grid(rows)
        self.assertEqual(m.cell((-.01,2.)),(-1,1))
        for i in range(len(rows)):
            ids,visible = m.neighbours(rows,i,cells)
            self.assertNotIn(i,ids)
            self.assertEqual(visible,[j for j,p in enumerate(rows) if i!=j and dist(rows[i][:2],p[:2])<=2])

    def test_symmetry_and_missing_neighbours(self):
        single = (m.bird(0,0),)
        self.assertEqual(m.step(single),((0.,2/60,0.,2.),))
        self.assertEqual(m.step(single,m.ORDER,goal=(0,0)),m.step(single))
        self.assertEqual(m.step(single*2),m.step(single)*2)
        straight = tuple(m.bird(i*1.5,0) for i in range(5))
        self.assertEqual(m.simulate(straight,120,('alignment',)),m.simulate(straight,120,()))

    def test_json_replay_and_inputs(self):
        self.assertEqual(self.doc,json.loads(json.dumps(self.doc,allow_nan=False)))
        self.assertEqual(self.doc,m.report())
        self.assertFalse(self.doc['measuredTime'] or self.doc['gameInternals'])
        for scene,ticks in (('missing',1),('turn',-1),('turn',True)):
            with self.assertRaises(ValueError):
                m.trajectory(scene,ticks)
        for rows in ((),((0,0,0,0),),((0,0,float('nan'),2),)):
            with self.assertRaises(ValueError):
                m.simulate(rows,10)
        with self.assertRaises(ValueError):
            m.trajectory('alignment',rules=('unknown',))
        with self.assertRaises(ValueError):
            m.trajectory('turn',method='bad')


if __name__=='__main__':
    unittest.main()
