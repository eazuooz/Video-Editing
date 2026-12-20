"""Movement, pointing, reach, camera transition and projected volume tests."""
import json
import math
import unittest

import bell192 as b


class Court(unittest.TestCase):
    def test_selection_and_release(self):
        self.assertEqual(b.choose(b.START),'A')
        self.assertEqual(b.choose((400,-200)),'B')
        self.assertEqual(b.choose((200,-150)),'A')
        self.assertEqual(b.choose(b.START,'A'),'B')
        self.assertEqual(b.choose(b.START,'B'),'A')
        for n,k in [(29,None),(30,'A'),(89,'A'),(90,None)]:
            s=b.frame('select',n)
            self.assertEqual(s['focus'],k)
            self.assertEqual(s['cue'] is None,k is None)
        f=b.frame('select',30)
        self.assertEqual(f['posCm'],[50,-300])
        self.assertAlmostEqual(f['yaw'],math.degrees(math.atan2(-50,300)))
        self.assertEqual(f['yaw'],f['camera']['yaw'])
        self.assertEqual(b.frame('select',91)['posCm'],[55,-300])

    def test_right_input(self):
        free=b.frame('free',60)
        orb=b.frame('orbit',60)
        self.assertEqual(free['key'],orb['key'])
        self.assertEqual(free['posCm'],[300,-300])
        self.assertAlmostEqual(free['distancesCm']['A'],math.sqrt(180000))
        self.assertEqual(free['yaw'],90)
        self.assertEqual(free['camera']['yaw'],0)
        self.assertEqual(b.heading(free['posCm'],'A'),-45)
        self.assertAlmostEqual(orb['distancesCm']['A'],300)
        self.assertAlmostEqual(math.radians(orb['yaw']),-1)
        self.assertGreater(orb['posCm'][0],0)
        self.assertGreater(orb['posCm'][1],-300)

    def test_orbit_constant_arc_then_reverse(self):
        for t in range(121):
            s=b.frame('orbit',t)
            self.assertAlmostEqual(s['distancesCm']['A'],300)
            x,z=s['posCm']
            dx,dz=s['forward']
            self.assertAlmostEqual(x+300*dx,0)
            self.assertAlmostEqual(z+300*dz,0)
            self.assertEqual(s['posCm'],b.frame('orbit',120-t)['posCm'])
            if t:
                prev=b.frame('orbit',t-1)
                self.assertAlmostEqual(abs(math.radians(s['yaw']-prev['yaw']))*300,5)
                self.assertEqual(s['key'],'right' if t<=60 else 'left')
        self.assertEqual(b.frame('orbit',120)['posCm'],list(b.START))

    def test_distance_gate(self):
        for t,d,ok in [(0,300,False),(19,205,False),(20,200,True),(40,200,True),
                       (41,205,False),(80,400,False),(120,300,False)]:
            f=b.frame('approach',t)
            self.assertEqual(f['cue']['rangeCm'],d)
            self.assertIs(f['cue']['inReach'],ok)
            self.assertEqual(f['yaw'],0)
        self.assertEqual(b.frame('approach',41)['key'],'back')
        self.assertEqual(b.frame('switch',100)['posCm'],[200,-300])
        self.assertFalse(b.frame('switch',99)['cue']['inReach'])
        self.assertTrue(b.frame('switch',100)['cue']['inReach'])

    def test_identity_not_tied_to_turn_completion(self):
        a=b.frame('switch',29)
        self.assertEqual(a['focus'],'A')
        self.assertEqual(a['cue']['shape'],'circle')
        self.assertEqual(a['cue']['pitch'],'low')
        for t in range(30,61):
            s=b.frame('switch',t)
            self.assertEqual(s['focus'],'B')
            self.assertEqual(s['cue']['atCm'],[400,207,-300])
            self.assertEqual(s['cue']['shape'],'triangle')
            self.assertEqual(s['cue']['pitch'],'high')
            self.assertNotEqual(s['cue']['color'],a['cue']['color'])
            self.assertAlmostEqual(s['camera']['yaw'],3*(t-30))
            self.assertEqual(s['camera']['yaw'],s['yaw'])
            self.assertEqual(s['posCm'],list(b.START))
            self.assertEqual(b.frame('snap',t)['yaw'],90)
        for t in range(60,121):
            self.assertEqual(b.frame('snap',t)['camera'],b.frame('switch',t)['camera'])

    def test_perspective_and_room(self):
        for case in b.CASES:
            for t in range(121):
                s=b.frame(case,t)
                rig=s['camera']
                self.assertLess(math.dist(b.project(rig,rig['aimCm']),[540,540]),1e-8)
                self.assertLess(math.hypot(*s['posCm'])+36,b.ARENA)
                self.assertGreater(min(s['distancesCm'].values()),36+25)
                self.assertGreaterEqual(min(s['marginPx'].values()),24)
                self.assertGreater(s['clearPx'],23)
                self.assertGreater(s['bellGapPx'],150)
                if s['focus'] and not (case=='switch' and 30<=t<60):
                    # Both subjects remain centered horizontally outside a turn.
                    self.assertAlmostEqual(b.project(rig,s['cue']['atCm'])[0],540)
                    x,z=s['posCm']
                    self.assertAlmostEqual(b.project(rig,(x,0,z))[0],540)

    def test_inputs_and_mutation(self):
        for args in [('other',0),('free',-1),('snap',True),('orbit',121),('switch',1.5)]:
            self.assertRaises(ValueError,b.frame,*args)
        self.assertRaises(ValueError,b.heading,(0,0),'A')
        self.assertRaises(ValueError,b.choose,b.START,'C')
        rig=b.frame('orbit',30)['camera']
        self.assertRaises(ValueError,b.project,rig,rig['eyeCm'])
        s=b.frame('switch',30)
        s['cue']['atCm'][0]=-1
        self.assertEqual(b.frame('switch',30)['cue']['atCm'][0],400)

    def test_native_report(self):
        r=b.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r['switch']['yaw'],[0,0,45,90])
        self.assertEqual(r['snap']['maxTickDeg'],90)
        self.assertEqual(r['switch']['maxTickDeg'],3)
        self.assertEqual(r['framing']['frames'],726)


if __name__=='__main__':
    unittest.main()
