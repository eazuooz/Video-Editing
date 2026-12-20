"""CPU checks for the 60 Hz magnetic robot and its stopped controls."""
import json
import math
import unittest

import climb140 as m


class InspectionRobot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials={key:[m.frame(key,t) for t in range(m.LAST+1)] for key in m.CASES}
        cls.normal=cls.trials['climb']

    def test_track_axes_and_corner(self):
        for s,expected,heading in ((0,(.30,1.05,0),90.),(m.BEND,(.30,2.25,0),90.),
                                   (m.EXIT,(.75,2.70,0),0.),(m.STOP[-1],(2.55,2.70,0),0.)):
            point,angle=m.rail(s)
            self.assertLess(math.dist(point,expected),1e-10)
            self.assertAlmostEqual(angle,heading)
            a,b=m.rail(s-1e-6)[0],m.rail(s+1e-6)[0]
            self.assertAlmostEqual(math.dist(a,b),2e-6)
        for j in range(1,100):
            center,angle=m.rail(m.BEND+(m.EXIT-m.BEND)*j/100)
            self.assertAlmostEqual(math.dist(center,(.75,2.25,0)),.45)
            self.assertAlmostEqual(angle,90-.9*j)

    def test_reach_then_overlap_then_pull(self):
        self.assertEqual(m.LAST,540)
        self.assertEqual([e['arm'] for e in m.timeline()],[1,0,1,0,1,0])
        for entry in m.timeline():
            k=entry['step']
            j=entry['arm']
            lift,latch,release,done=(entry[name] for name in ('reach','latch','release','arrive'))
            self.assertEqual((latch-lift,release-latch,done-release),(24,6,36))
            self.assertEqual(self.normal[latch-1]['supports'],[1-j])
            self.assertEqual(self.normal[latch]['events'],['latch'])
            self.assertEqual(self.normal[release]['events'],['release'])
            self.assertEqual(self.normal[done]['events'],['arrive'])
            self.assertTrue(all(s['s']==m.STOP[k-1] for s in self.normal[lift:release+1]))
            self.assertTrue(all(s['supports']==[0,1] for s in self.normal[latch:release]))
            self.assertLess(self.normal[release]['s'],self.normal[release+1]['s'])
            self.assertEqual(self.normal[done]['s'],m.STOP[k])
            self.assertEqual(self.normal[done+1]['stage'],'settle')
            for s in self.normal[release:done+1]:
                arm=s['arms'][j]
                self.assertEqual(s['supports'],[j])
                self.assertEqual(arm['tip'],m.plate(k)['point'])
                self.assertAlmostEqual(s['command'],math.dist(arm['tip'],arm['socket']),places=11)
            self.assertTrue(all(self.normal[t]['command']>self.normal[t+1]['command'] for t in range(release,done)))

    def test_winding_is_constrained_by_the_contact(self):
        for j in range(1,7):
            initial=m.wind(j,0)[1]
            end=m.wind(j,36)[1]
            self.assertAlmostEqual(initial,math.hypot(.65,.75) if j==3 else math.hypot(.3,.8))
            self.assertAlmostEqual(end,math.hypot(.3,.2))
            self.assertAlmostEqual(m.wind(j,18)[1],(initial+end)/2)
            travelled=[m.wind(j,t)[0] for t in range(37)]
            self.assertTrue(all(a<b for a,b in zip(travelled,travelled[1:])))

    def test_exact_reach_no_phantom_plate(self):
        target=m.plate(3)['point']
        start=[target[0],2.,target[2]]
        self.assertEqual(m.contact(m.plates(),start,target,1),3)
        self.assertEqual(m.contact(m.plates(),start,target,0),-1)
        self.assertEqual(m.contact(m.plates('gap'),start,target,1),-1)
        start[1]-=.000001
        self.assertEqual(m.contact(m.plates(),start,target,1),-1)
        self.assertEqual([p['id'] for p in m.plates('gap')],[0,1,2,4,5,6])

    def test_failure_and_brakes_diverge_only_at_the_intervention(self):
        for name,common in (('gap',204),('held',210),('braked',210)):
            w=self.trials[name]
            for t in range(common):
                self.assertEqual(dict(w[t],case='climb'),self.normal[t])
            self.assertTrue(all(s['s']==m.BEND and s['command'] is None for s in w[common:]))
            self.assertEqual(w[204]['arms'][1]['tip'],m.plate(3)['point'])
        self.assertEqual(self.trials['gap'][204]['events'],['miss'])
        self.assertEqual(self.trials['gap'][204]['arms'][1]['fixed'],-1)
        self.assertEqual(self.trials['gap'][-1]['supports'],[0])
        self.assertEqual(self.trials['held'][210]['events'],['keepBoth'])
        self.assertEqual(self.trials['held'][-1]['supports'],[0,1])
        self.assertEqual(self.trials['braked'][210]['events'],['release','brake'])
        self.assertEqual(self.trials['braked'][-1]['supports'],[1])

    def test_free_motion_and_damping(self):
        w=self.trials['braked']
        initial=w[210]['arms'][0]
        self.assertEqual(initial['tip'],m.plate(2)['point'])
        self.assertEqual(initial['velocity'],[0.,0.,0.])
        self.assertEqual(w[211]['arms'][0]['mode'],'free')
        self.assertEqual(w[210]['arms'][0]['cable'],w[209]['arms'][0]['cable'])
        self.assertEqual(w[210]['arms'][1]['tip'],w[540]['arms'][1]['tip'])
        self.assertEqual(w[210]['modules'][0],w[540]['modules'][0])
        eq=initial['equilibrium']
        self.assertAlmostEqual(eq[0],.38)
        self.assertAlmostEqual(eq[1],2.25-.05-9.81/180)
        def energy(s):
            a=s['arms'][0]
            return sum(v*v for v in a['velocity'])/2+m.SPRING*math.dist(a['tip'],eq)**2/2
        self.assertTrue(all(energy(w[t])>energy(w[t+1]) for t in range(210,330)))
        turns=m.report()['isolatedRelease']['turnsTickOffsetX']
        self.assertEqual([v[0] for v in turns],[224,238,253])
        a,b,c=[v[1] for v in turns]
        self.assertTrue(a>-b>c>0)
        self.assertLess(math.dist(w[540]['arms'][0]['tip'],eq),1e-5)
        self.assertEqual(m.spring_step(eq,[0.]*3,initial['socket']),(eq,[0.]*3))

    def test_lag_angular_follow_and_headroom(self):
        r=m.report()
        self.assertEqual(r['firstMotion'],[31,32,33,34,35])
        self.assertEqual(r['bending'],[211,226,237,251,324])
        self.assertEqual(r['allUnderCeiling'],418)
        self.assertTrue(all(x['heading']==0. for x in self.normal[-1]['modules']))
        for name,w in self.trials.items():
            active={p['id']:p for p in m.plates(name)}
            for s in w:
                self.assertTrue(s['supports'])
                self.assertEqual(s['supports'],[a['id'] for a in s['arms'] if a['fixed']>=0])
                for j,link in enumerate(s['modules']):
                    x,y,z=link['center']
                    self.assertLessEqual(m.RADIUS,y)
                    self.assertGreaterEqual(x,m.RADIUS)
                    self.assertLessEqual(y+m.RADIUS,m.CEILING)
                    if j:
                        self.assertGreater(link['link'],2*m.RADIUS)
                        self.assertLess(link['link'],.30)
                        self.assertLess(link['s'],s['modules'][j-1]['s'])
                for arm in s['arms']:
                    if arm['fixed']>=0:
                        plate=active[arm['fixed']]
                        self.assertEqual(arm['tip'],plate['point'])
                        self.assertEqual(arm['id'],plate['arm'])
                    path=arm['cable']
                    self.assertEqual(path[0],arm['socket'])
                    self.assertEqual(path[-1],arm['tip'])
                    self.assertLessEqual(sum(math.dist(a,b) for a,b in zip(path,path[1:])),m.SPAN)
                    for x,y,z in path:
                        self.assertEqual(z,m.LANES[arm['id']])
                        self.assertTrue(0<=x<=3 and 0<=y<=m.CEILING)

    def test_independent_frames_and_short_report(self):
        a=m.frame('climb',246)
        a['arms'][0]['tip'][0]=900
        self.assertEqual(m.frame('climb',246),self.normal[246])
        for t in (0,24,30,180,204,224,246,540):
            row=m.frame('climb',t)
            self.assertEqual(row,json.loads(json.dumps(row,allow_nan=False)))
        r=m.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertFalse(r['gameInternals'])
        self.assertLess(len(json.dumps(r)),4000)

    def test_input_errors(self):
        for t in (-1,541,False,1.5):
            with self.assertRaises(ValueError):
                m.frame('climb',t)
        for step,t in ((0,0),(7,1),(2,-1),(1,37),(True,3)):
            with self.assertRaises(ValueError):
                m.wind(step,t)
        with self.assertRaises(ValueError):
            m.frame('bad',0)
        with self.assertRaises(ValueError):
            m.plate(-1)


if __name__=='__main__':
    unittest.main()
