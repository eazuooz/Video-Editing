"""Pure CPU checks of the carriage clock, the half-open gate and exact disk contact."""
import json
import math
import unittest

import sweep124 as m


class SweepTests(unittest.TestCase):
    def test_visible_vs_enabled(self):
        rows = [m.pose(t) for t in range(30)]
        self.assertEqual([r['tick'] for r in rows if r['active']], list(range(12,18)))
        self.assertEqual([r['tick'] for r in rows if r['overlap']], list(range(11,19)))
        self.assertTrue(all(r['eligible'] == (r['active'] and r['overlap']) for r in rows))
        self.assertEqual(m.measure()['sampledTicks'], list(range(12,18)))
        self.assertEqual(m.sweep(0,30,gated=False),
                         dict(enter=10.5,leave=18.5,leaveIncluded=True))
        self.assertEqual(m.sweep(0,30),dict(enter=12,leave=18,leaveIncluded=False))
        self.assertAlmostEqual(m.pose(10.5)['distance'],5)
        self.assertAlmostEqual(m.pose(18.5)['clearance'],0)
        self.assertFalse(m.pose(11)['eligible'])
        self.assertFalse(m.pose(18)['eligible'])

    def test_active_edges_and_tangency(self):
        self.assertIsNone(m.sweep(0,30,(7.5,3)))
        self.assertEqual(m.sweep(0,30,(7.5,3),gated=False)['enter'],18)
        self.assertEqual(m.sweep(0,30,(-6.5,3)),dict(enter=12,leave=12,leaveIncluded=True))
        self.assertIsNone(m.sweep(11,12,(-6.5,3)))
        for x in (-8,8):
            self.assertIsNone(m.sweep(0,30,(x,3)))
            self.assertIsNotNone(m.sweep(0,30,(x,3),gated=False))
        # A single instant at 14.5 belongs only to the second subinterval.
        self.assertIsNone(m.sweep(14,14.5,(0,5)))
        self.assertEqual(m.sweep(14.5,15,(0,5)),dict(enter=14.5,leave=14.5,leaveIncluded=True))
        self.assertIsNone(m.sweep(14,15,(0,5.001)))
        self.assertIsNotNone(m.sweep(14,15,(0,2),thin=True))
        self.assertIsNone(m.sweep(14,15,(0,2.001),thin=True))

    def test_ten_even_phases(self):
        rows=list(m.trials())
        self.assertEqual(len(rows),10)
        self.assertEqual([r['index'] for r in rows if not r['sampledTicks']],[3,4,5,6,7])
        self.assertEqual([r['target'][0] for r in rows],[-8,-6.4,-4.8,-3.2,-1.6,0,1.6,3.2,4.8,6.4])
        for j,r in enumerate(rows):
            a=r['contact']
            self.assertAlmostEqual(a['enter'],13.75+j/10)
            self.assertAlmostEqual(a['leave'],14.25+j/10)
            self.assertIsNone(r['thin'])
            self.assertIn(14,r['sweptTicks'])
            self.assertEqual(r['visible'],a)
        self.assertTrue(all(r['sampledTicks'] for r in m.trials(8)))

    def test_midpoint_is_skipped(self):
        self.assertEqual(m.position(14,m.FAST),(-8,0))
        self.assertEqual(m.position(15,m.FAST),(8,0))
        for tick in (14,15):
            self.assertAlmostEqual(m.pose(tick,speed=m.FAST)['distance'],math.sqrt(73))
            self.assertFalse(m.pose(tick,speed=m.FAST)['eligible'])
        window=m.sweep(14,15,speed=m.FAST)
        self.assertEqual(window,dict(enter=14.25,leave=14.75,leaveIncluded=True))
        self.assertTrue(m.pose(14.5,speed=m.FAST)['eligible'])
        self.assertIsNone(m.sweep(14,15,speed=m.FAST,thin=True))

    def test_hold_and_rail_boundary(self):
        self.assertEqual(m.position(30,m.FAST),(24,0))
        self.assertEqual(m.sweep(0,5,(-24,3),m.FAST,gated=False),
                         dict(enter=0,leave=5,leaveIncluded=False))
        self.assertIsNone(m.sweep(0,5,(0,3),m.FAST,gated=False))
        self.assertEqual(m.position(11.5,8),(-22,0))
        self.assertEqual(m.sweep(11,12,(-22,5),8,gated=False),
                         dict(enter=11.5,leave=11.5,leaveIncluded=True))

    def test_against_independent_nearest_point(self):
        # Test the geometric minimum on each segment independently of root solving.
        for step in (1,4,8,16):
            for x,y in ((0,3),(-8,3),(7.5,3),(3.2,3),(0,5),(8,-1),(24,2)):
                for t in range(30):
                    a,b=m.position(t,step)[0],m.position(t+1,step)[0]
                    closest=max(a,min(x,b))
                    distance=math.hypot(closest-x,y)
                    expected=distance<=5 and not (distance==5 and closest==b and a<b)
                    self.assertEqual(m.sweep(t,t+1,(x,y),step,gated=False) is not None,expected)
                    self.assertEqual(m.sweep(t,t+1,(x,y),step) is not None,expected and 12<=t<18)

    def test_json_and_rejected_parameters(self):
        report=json.loads(json.dumps(m.report(),allow_nan=False))
        self.assertEqual(report,m.report())
        self.assertEqual(report['fast']['sampledHits'],5)
        self.assertEqual(report['fast']['sweptHits'],10)
        self.assertEqual(report['fast']['thinHits'],0)
        self.assertEqual(report['activeSeconds'],[.2,.3])
        self.assertEqual(len(report['xKeys']['normal']),31)
        for args in ((-1,1),(5,5),(1,31),(True,10),(0,30,(3,)),(0,30,(3,4),0)):
            self.assertRaises(ValueError,m.sweep,*args)
        for t in (-1,30,float('inf'),float('nan')):
            self.assertRaises(ValueError,m.pose,t)


if __name__=='__main__':
    unittest.main()
