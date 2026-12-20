import json
import math
import unittest

import nook173 as m


class FloorVisibility(unittest.TestCase):
    def test_equal_probability_cosine_strata(self):
        self.assertEqual(len(set(m.RAYS)),32)
        for j,(x,y,z) in enumerate(m.RAYS):
            self.assertAlmostEqual(math.hypot(x,y,z),1)
            self.assertGreater(y,0)
            self.assertAlmostEqual(x*x+z*z,(j//8+.5)/4)
        for axis in (0,2):
            self.assertAlmostEqual(sum(r[axis] for r in m.RAYS),0)

    def test_same_point_directions_and_overhead_control(self):
        for case,n in (('clear',0),('contact',16),('raised',10),('wall',16),('corner',24)):
            f=m.frame(case,0)
            self.assertEqual(f['origin'],[0,0,0])
            self.assertEqual(f['full'],dict(blocked=n,open=32-n,visibility=(32-n)/32))
            self.assertEqual(f['full'],f['cropped'])
            self.assertIsNone(f['overhead']['hit'])
            for ray,expected in zip(f['rays'],m.RAYS,strict=True):
                self.assertLess(math.dist(ray['unit'],expected),1e-12)
                self.assertAlmostEqual(math.dist(f['origin'],ray['end']),ray['metres'])
                self.assertTrue(0<ray['metres']<=m.RADIUS)
                if not ray['hit']:
                    self.assertEqual(ray['metres'],m.RADIUS)
                if case=='corner':
                    x,_,z=ray['unit']
                    self.assertEqual(bool(ray['hit']),x>0 or z>0)

    def test_nearest_hit_range_and_parallel_axis(self):
        boxes,_=m.room('contact',0)
        near=m.cast(boxes,(1,1,0))
        self.assertEqual(near['hit'],'chest')
        self.assertAlmostEqual(near['metres'],.02*math.sqrt(2))
        self.assertLess(math.dist(near['end'],(.02,.02,0)),1e-12)
        self.assertIsNone(m.cast(boxes,(0,2,0))['hit'])
        self.assertIsNone(m.cast(boxes,(-1,1,0))['hit'])
        self.assertIsNone(m.cast(boxes,(1,1,0),radius=.025)['hit'])
        self.assertEqual(m.cast(boxes,(1,1,0),radius=near['metres'])['hit'],'chest')
        wall=dict(name='far',lo=[.12,0,-.1],hi=[.22,.25,.1])
        for order in (boxes+[wall],[wall]+boxes):
            self.assertEqual(m.cast(order,(2,2,0))['hit'],'chest')
        # A 45-degree ray can enter a raised object through its underside.
        raised,_=m.room('raised',0)
        self.assertLess(math.dist(m.cast(raised,(1,1,0))['end'],(.20,.20,0)),1e-12)
        self.assertIsNone(m.cast(raised,(5,1,0))['hit'])

    def test_lift_changes_height_only(self):
        self.assertEqual(m.frame('lift',0)['rays'],m.frame('contact',0)['rays'])
        self.assertEqual(m.frame('lift',60)['rays'],m.frame('raised',0)['rays'])
        for t in range(61):
            f=m.frame('lift',t)
            b=f['boxes'][0]
            self.assertAlmostEqual(b['hi'][1]-b['lo'][1],.2)
            self.assertEqual(b['lo'][::2],[.02,-.2])
            self.assertAlmostEqual(b['hi'][0],.42)
            self.assertEqual(b['hi'][2],.20)
            self.assertEqual(f['viewport'],list(m.WINDOW))
        self.assertEqual(m.frame('lift',30)['full']['blocked'],14)

    def test_missing_offscreen_information(self):
        f=m.frame('crop',0)
        self.assertEqual(f['full']['blocked'],16)
        self.assertEqual(f['cropped']['blocked'],0)
        self.assertLess(0,f['viewport'][1])
        self.assertLess(f['viewport'][1],f['boxes'][0]['lo'][0])
        base=m.frame('contact',0)
        for t in range(61):
            g=m.frame('pan',t)
            self.assertEqual(g['boxes'],base['boxes'])
            self.assertAlmostEqual(g['viewport'][1]-g['viewport'][0],1)
            self.assertEqual(g['full'],base['full'])
            self.assertEqual(g['cropped']['blocked'],16 if t<55 else 0)
            for a,b in zip(g['rays'],base['rays']):
                self.assertEqual(a['end'],b['end'])
                self.assertEqual(a['hit'],b['hit'])

    def test_sampling_limits_and_json(self):
        report=m.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        self.assertEqual([r['blocked'] for r in report['probe']],[16,14,6,4,0])
        self.assertEqual(report['moreSamples']['directions'],1024)
        self.assertEqual(report['moreSamples']['blocked'],dict(contact=460,raised=320,corner=744))
        for case in m.CASES:
            f=m.frame(case,17)
            self.assertEqual(f,json.loads(json.dumps(f,allow_nan=False)))

    def test_input_guards(self):
        for name,t in [('unknown',0),('pan',-1),('lift',61),('wall',True),('clear',1.)]:
            with self.assertRaises(ValueError):
                m.frame(name,t)
        for n in (0,False,-2,1.5):
            with self.assertRaises(ValueError):
                m.directions(n,8)
        for d in ((0,0,0),(1,-1,0),(0,math.inf,0),(math.nan,1,0)):
            with self.assertRaises(ValueError):
                m.cast([],d)
        for r in (0,-1,math.inf,True):
            with self.assertRaises(ValueError):
                m.cast([],(0,1,0),radius=r)


if __name__=='__main__':
    unittest.main()
