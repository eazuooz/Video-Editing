"""CPU checks for the catch experiment and separate landing clock."""
import json
import math
import unittest

import catch139 as m


class CatchTest(unittest.TestCase):
    def test_sphere_against_disc_including_exact_rim(self):
        for ball in ([0,10,0],[30,10,0],[0,6,38],[0,0,40],[24,0,32]):
            for camera in ('front','side'):
                r=m.inspect(ball,camera=camera)
                self.assertAlmostEqual(r['gap'],0)
                self.assertTrue(r['contact'] and r['accepted'] and r['overlap'])
        self.assertFalse(m.inspect([0,6.01,38])['contact'])
        self.assertTrue(m.inspect([0,10,0],panel=True)['accepted'])

    def test_orthographic_footprint(self):
        self.assertEqual(m.project([2,0,40],'top'),[2,40])
        self.assertEqual(m.project([2,0,40],'front'),[2,4])
        self.assertEqual(m.project([2,0,40],'side'),[40,-.2])
        # A ray toward either eye projects to a single image point.
        for camera,ray in [('front',[0,m.SIN,-m.COS]),('side',[m.COS,m.SIN,0])]:
            self.assertAlmostEqual(math.hypot(*m.project(ray,camera)),0)
        self.assertEqual(m.inspect([1,0,1])['nearestUV'],[1,.1])

    def test_oblique_ellipse_distance_against_sampled_outline(self):
        for ball in ([17,10,20],[-35,3,7],[29,-7,0]):
            r=m.inspect(ball)
            x,y=r['ballUV']
            a,b=r['nearestUV']
            self.assertAlmostEqual((a/30)**2+(b/3)**2,1)
            approx=min(math.hypot(x-30*math.cos(i*math.tau/8192),
                                  y-3*math.sin(i*math.tau/8192)) for i in range(8192))
            self.assertAlmostEqual(approx,r['screenGap']+10,delta=.0001)

    def test_same_gap_different_view(self):
        a,b=(m.frame(c,30) for c in ('help','side'))
        for key in ('ball','tray','topBall','topTray','helpEnabled'):
            self.assertEqual(a[key],b[key])
        for r in (a,b):
            self.assertEqual(r['geometry']['gap'],5)
            self.assertFalse(r['geometry']['contact'])
            self.assertTrue(r['geometry']['nearby'] and r['geometry']['clear'])
        self.assertAlmostEqual(a['geometry']['screenGap'],-8.5)
        self.assertAlmostEqual(b['geometry']['screenGap'],5)
        self.assertEqual((a['result'],b['result']),('assist','miss'))

    def test_guide_alone_does_not_move_tray_or_change_score(self):
        for base,guide in zip(m.trajectory('strict'),m.trajectory('arrow')):
            self.assertIsNone(base['arrow'])
            self.assertEqual(guide['arrow'],[[0,0,0],[0,0,45]])
            for key in ('ball','tray','geometry','event','result'):
                self.assertEqual(base[key],guide[key])
        self.assertEqual(guide['result'],'miss')
        run=m.trajectory('aimed')
        self.assertEqual([run[t]['tray'][2] for t in (0,10,20,29)],[0,5,10,10])
        self.assertEqual(run[20]['arrow'],[[0,0,10],[0,0,45]])
        self.assertGreater(run[20]['ball'][1],10)
        self.assertEqual(run[29]['result'],'contact')
        self.assertAlmostEqual(run[29]['ball'][1],math.sqrt(75))

    def test_range_and_depth_only(self):
        shots=m.report()['cases']
        for key in ('limit','outside','far','lateral'):
            self.assertTrue(shots[key]['overlap'] and shots[key]['clear'])
        self.assertTrue(shots['limit']['nearby'] and shots['limit']['assisted'])
        self.assertEqual(shots['limit']['depthGap'],0)
        for key in ('outside','far'):
            self.assertFalse(shots[key]['nearby'] or shots[key]['accepted'])
        self.assertAlmostEqual(shots['far']['screenGap'],-4)
        self.assertTrue(shots['lateral']['nearby'])
        self.assertEqual(shots['lateral']['depthGap'],5)
        self.assertFalse(shots['lateral']['assisted'])
        self.assertTrue(m.inspect([0,0,-50],helped=True)['assisted'])

    def test_blocker_only_when_on_ray(self):
        g=m.frame('hidden',30)['geometry']
        self.assertTrue(g['overlap'] and g['nearby'])
        self.assertFalse(g['clear'] or g['accepted'])
        self.assertTrue(m.frame('hidden',0)['geometry']['clear'])
        for ball in ([21,0,45],[0,0,-111],[0,30,45]):
            self.assertTrue(m.inspect(ball,panel=True)['clear'])
        self.assertTrue(m.inspect([0,0,45],camera='side',panel=True)['clear'])

    def test_one_scoring_tick_and_no_tunneling(self):
        for case in m.CASES:
            run=m.trajectory(case)
            self.assertEqual([r['tick'] for r in run],list(range(38)))
            event,=[r for r in run if r['event']]
            at=event['decisionTimeTicks']
            decision=event['tick']
            self.assertEqual(decision,math.ceil(at))
            self.assertAlmostEqual(event['ball'][1],120-480*(at/60)**2)
            for r in run:
                self.assertAlmostEqual(r['freeBall'][1],120-480*(r['tick']/60)**2)
                hold=r['tick']>=decision and event['event']!='miss'
                self.assertEqual(r['heldForReview'],hold)
                self.assertEqual(r['geometry']['accepted'],hold)
                self.assertEqual(r['ball'],event['ball'] if hold else r['freeBall'])
                self.assertEqual(r['result'],None if r['tick']<decision else event['event'])
        self.assertEqual(m.frame('center',29)['ball'],[0,10,0])
        self.assertEqual(m.frame('edge',30)['event'],'contact')
        self.assertEqual(m.frame('help',30)['event'],'assist')
        self.assertLess(m.frame('strict',37)['ball'][1],0)

    def test_report_is_reentrant_json(self):
        report=m.report()
        self.assertEqual(json.loads(json.dumps(report,allow_nan=False)),report)
        report['cases']['center']['ball'][0]=500
        self.assertEqual(m.report()['cases']['center']['ball'][0],0)
        self.assertEqual((report['hz'],report['units']),(60,'cm'))

    def test_invalid_inputs(self):
        for wrong in (-1,38,5.,True):
            with self.assertRaises(ValueError):
                m.frame('strict',wrong)
        for fn,args in [(m.frame,('other',0)),(m.inspect,([0,math.inf,0],)),
                        (m.project,([0,0,1],'???')),(m.inspect,([0,0,1],0,'top')),
                        (m.jump,('invalid',0)),(m.jump,('buffer',97)),(m.jump,('early',0,-1))]:
            with self.assertRaises(ValueError):
                fn(*args)


class LandingTest(unittest.TestCase):
    def test_28th_tick_jump(self):
        jumps=m.report()['jumps']
        for rule in jumps.values():
            self.assertAlmostEqual(rule['pressHeight'],15.46666666666667)
        self.assertEqual(jumps['strict']['touches'],[30])
        self.assertIsNone(jumps['strict']['takeoff'])
        self.assertEqual(jumps['early']['takeoff'],28)
        self.assertEqual(jumps['early']['touches'],[90])
        self.assertEqual(jumps['buffer']['takeoff'],30)
        self.assertEqual(jumps['buffer']['touches'],[30,90])
        self.assertEqual(jumps['buffer']['pending'],[28,29])

    def test_launch_from_actual_height(self):
        for mode,takeoff in [('early',28),('buffer',30)]:
            a=m.jump(mode,takeoff)
            self.assertTrue(a['launch'] and not a['grounded'])
            self.assertEqual(a['touch'],mode=='buffer')
            self.assertEqual(a['height'],m.jump('strict',takeoff)['height'])
            self.assertEqual(m.jump(mode,takeoff+30)['phase'],'apex')
            self.assertAlmostEqual(m.jump(mode,takeoff+30)['height'],a['height']+120)
            self.assertTrue(m.jump(mode,90)['grounded'])

    def test_buffer_inclusive_and_early_threshold(self):
        self.assertFalse(m.jump('early',27,27)['launch'])
        self.assertTrue(m.jump('early',28,28)['launch'])
        self.assertTrue(m.jump('buffer',30,27)['launch'])
        self.assertTrue(m.jump('buffer',29,26)['pending'])
        r=m.jump('buffer',30,26)
        self.assertTrue(r['expired'] and r['touch'])
        self.assertFalse(r['launch'] or r['pending'])

    def test_single_use_even_after_second_landing(self):
        for mode in m.MODES:
            for press in range(37):
                run=[m.jump(mode,t,press) for t in range(97)]
                self.assertEqual([r['tick'] for r in run if r['press']],[press])
                expected=([press] if press>=30 or mode=='early' and press>=28 else
                          [30] if mode=='buffer' and press>=27 else [])
                self.assertEqual([r['tick'] for r in run if r['launch']],expected)
                self.assertTrue(all(r['height']>=0 for r in run))
                self.assertTrue(run[-1]['grounded'])


if __name__=='__main__':
    unittest.main()
