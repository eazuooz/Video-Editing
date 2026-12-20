import json
import math
import unittest

import cover153 as c


class PaintTest(unittest.TestCase):
    def test_same_sign_only_collider_changes(self):
        bare=c.cast(attached=False)
        self.assertEqual(bare,c.cast(collides=False))
        self.assertEqual(bare,c.cast(attached=False,collides=False))
        self.assertEqual((bare['target'],bare['timeTicks'],bare['centerZ']),('body',28,-.05))
        active=c.cast()
        self.assertEqual((active['target'],active['timeTicks'],active['centerZ']),('sign',20,-.45))
        self.assertEqual(active['point'],[0,1.1,-.4])
        self.assertAlmostEqual(bare['point'][2]-active['point'][2],.40)
        for t in range(21):
            a,b=c.frame(t),c.frame(t,collides=False)
            self.assertEqual(a['ball'],b['ball'])
            self.assertTrue(a['attached'] and b['attached'])
            self.assertTrue(a['signActive'] and not b['signActive'])
        self.assertFalse(c.frame(0,attached=False)['signActive'])

    def test_stop_exactly_once_and_keep_paint_on_surface(self):
        for opts,first in (({},20),({'x':.33},21),({'collides':False},28),({'x':.36},28)):
            event=c.cast(**opts)
            states=[c.frame(t,**opts) for t in range(c.END+1)]
            self.assertEqual([s['tick'] for s in states if s['justHit']],[first])
            self.assertTrue(all(s['paint'] is None for s in states[:first]))
            self.assertTrue(all(s['paint']==event for s in states[first:]))
            for state in states[first:]:
                self.assertAlmostEqual(math.dist(state['ball'],state['paint']['point']),c.RADIUS)
            self.assertLess(states[first-1]['ball'][2],states[first]['ball'][2])

    def test_grazing_contact_between_ticks_not_rounded_to_penetration(self):
        for sign in (-1,1):
            edge=c.cast(x=sign*.33)
            self.assertEqual(edge['timeTicks'],20.2)
            self.assertEqual(edge['firstTick'],21)
            self.assertEqual(edge['point'],[sign*.30,1.10,-.40])
            self.assertEqual(c.frame(21,x=sign*.33)['ball'][2],-.44)
            self.assertEqual(c.cast(x=sign*.35)['timeTicks'],21)
            self.assertEqual(c.cast(x=sign*.350001)['target'],'body')
        self.assertEqual(c.cast(x=.33,y=1.44)['target'],'sign')
        self.assertEqual(c.cast(x=.34,y=1.44)['target'],'body')

    def test_visible_trim_is_not_collision_geometry(self):
        # At x=.36 the ball overlaps the mesh by .02, yet clears the test box by .01.
        self.assertAlmostEqual(c.MESH[0][1]-(.36-c.RADIUS),.02)
        self.assertAlmostEqual(.36-c.RADIUS-c.SIGN[0][1],.01)
        self.assertEqual(c.cast(x=.36),c.cast(x=.36,collides=False))
        self.assertEqual(c.cast(x=.36)['target'],'body')
        self.assertIsNone(c.cast(x=.56))
        self.assertIsNone(c.cast(y=1.76))
        self.assertEqual(c.frame(c.END,x=.56)['ball'][2],.95)

    def test_distinct_sight_lines_do_not_change_world_result(self):
        for opts in ({},{'collides':False},{'x':.33},{'x':.36},{'attached':False}):
            for t in range(c.END+1):
                a,b=(c.frame(t,view=v,**opts) for v in ('rear','side'))
                for key in ('ball','paint','justHit','signActive'):
                    self.assertEqual(a[key],b[key])
        a,b=(c.frame(24,collides=False,view=v) for v in ('rear','side'))
        self.assertEqual(a['ball'],[0.,1.1,-.25])
        self.assertEqual(a['centerBlockedBy'],'sign')
        self.assertIsNone(b['centerBlockedBy'])
        self.assertIsNone(c.frame(24,attached=False)['centerBlockedBy'])
        self.assertIsNone(c.frame(24)['centerBlockedBy'])
        self.assertEqual(b['projected'],[-.25,1.10,0.])

    def test_inputs_and_json(self):
        for tick in (-1,c.END+1,True,1.5):
            with self.assertRaises(ValueError):
                c.frame(tick)
        for opts in ({'x':math.nan},{'y':math.inf},{'attached':1},{'collides':0},{'view':'bad'}):
            with self.assertRaises(ValueError):
                c.frame(1,**opts)
        data=c.report()
        self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        data['boxes']['body'][0][0]=123
        self.assertEqual(c.report()['boxes']['body'][0][0],-.5)


if __name__=='__main__':
    unittest.main()
