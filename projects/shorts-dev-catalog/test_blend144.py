"""CPU-only timing, projection and contact invariants for the box experiment."""
import json
import unittest

import blend144 as m


class ThreeComputers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs={case:[m.frame(case,t) for t in range(m.END+1)] for case in m.CASES}
        cls.report=m.report()

    def test_shared_clock_and_impulse(self):
        for case,run in self.runs.items():
            self.assertEqual([r['tick'] for r in run if r['impact']],[12])
            self.assertEqual([r['tick'] for r in run if r['sent']],[18])
            self.assertEqual(run[11]['reference']['vx'],0.)
            self.assertEqual(run[12]['reference']['x'],0.)
            self.assertEqual(run[12]['reference']['vx'],4.)
            self.assertEqual(run[12]['clients']['A']['simulationVx'],6.)
            self.assertEqual(run[12]['clients']['B']['simulationVx'],2.)
            self.assertEqual(run[12]['clients']['A']['displayStep'],0.)
            self.assertIsNone(run[0]['clients']['A']['displayStep'])
            for r in run:
                self.assertEqual(r['reference'],self.runs['snap'][r['tick']]['reference'],case)

    def test_receiver_has_no_future_information(self):
        for case,run in self.runs.items():
            start=30 if case in ('snap','blend') else 60
            self.assertEqual([r['tick'] for r in run if r['received']],[start])
            for r in run[:start]:
                self.assertIsNone(r['packet'])
                self.assertIsNone(r['target'])
                for c in r['clients'].values():
                    self.assertIsNone(c['initialOffset'])
                    self.assertEqual(c['displayX'],c['predictedX'])
                    self.assertEqual(c['simulationVx'],c['predictedVx'])
            for r in run[start:]:
                p=r['packet']
                self.assertEqual((p['stamp'],p['x'],p['vx']),(18,.4,4.))
                self.assertEqual(p['age'],r['tick']-18)
                self.assertEqual(r['target']['x'],r['reference']['x'])
                self.assertEqual(r['target']['vx'],r['reference']['vx'])
                for c in r['clients'].values():
                    self.assertEqual((c['simulationX'],c['simulationVx']),
                                     (r['target']['x'],r['target']['vx']))
        self.assertEqual(self.runs['blend'][30]['target']['staleError'],-.8)
        self.assertEqual(self.runs['late'][60]['target']['staleError'],-2.8)

    def test_snap_vs_one_frame_displacement(self):
        r=self.runs['snap'][30]
        self.assertTrue(r['received'] and r['finished'])
        self.assertEqual(r['blend'],1.)
        a,b=r['clients'].values()
        self.assertEqual((a['displayX'],b['displayX']),(1.2,1.2))
        self.assertEqual((a['displayCorrection'],b['displayCorrection']),(-.6,.6))
        self.assertEqual((a['displayStep'],b['displayStep']),(-.5,19/30))
        self.assertEqual((a['displayStepPerSecond'],b['displayStepPerSecond']),(-30.,38.))
        self.assertEqual((a['simulationVx'],b['simulationVx']),(4.,4.))
        for c in r['clients'].values():
            self.assertEqual(c['remainingOffset'],0.)
            self.assertEqual(c['displayCorrection'],c['simulationCorrection'])

    def test_moving_target_and_exact_endpoints(self):
        run=self.runs['blend']
        start,mid,end=run[30],run[42],run[54]
        self.assertEqual([r['blend'] for r in (start,mid,end)],[0.,.5,1.])
        self.assertEqual([r['target']['x'] for r in (start,mid,end)],[1.2,2.,2.8])
        for name,sign in [('A',1),('B',-1)]:
            a,b,c=(r['clients'][name] for r in (start,mid,end))
            self.assertEqual(a['displayCorrection'],0.)
            self.assertEqual(a['simulationCorrection'],-sign*.6)
            self.assertEqual(a['remainingOffset'],sign*.6)
            self.assertEqual(b['remainingOffset'],sign*.3)
            self.assertEqual(b['displayX'],2.+sign*.3)
            self.assertEqual(c['remainingOffset'],0.)
            self.assertEqual(c['displayX'],2.8)
            self.assertNotEqual(c['displayStepPerSecond'],c['simulationVx'])
            self.assertEqual(run[55]['clients'][name]['displayStepPerSecond'],4.)
            self.assertEqual(a['displayStep'],a['predictedVx']/60)
            self.assertLess(self.report['cases']['blend']['clients'][name]['maxAbsStep'],
                            self.report['cases']['snap']['clients'][name]['maxAbsStep'])
        self.assertEqual(len(run[30:55]),25)
        self.assertAlmostEqual((end['tick']-start['tick'])/60,.4)

    def test_errors_shrink_even_when_the_display_reverses(self):
        for case,run in self.runs.items():
            d=self.report['cases'][case]
            start,finish=d['arrival'],d['finish']
            self.assertEqual([r['tick'] for r in run if r['finished']],[finish])
            for name in ('A','B'):
                errors=[abs(r['clients'][name]['remainingOffset']) for r in run[start:]]
                self.assertEqual(errors,sorted(errors,reverse=True))
                self.assertTrue(all(e>0 for e in errors[:finish-start]))
                self.assertTrue(all(e==0 for e in errors[finish-start:]))
                for r in run:
                    c=r['clients'][name]
                    self.assertAlmostEqual(c['displayX']-c['simulationX'],c['remainingOffset'])
                    self.assertAlmostEqual(c['displayX']-r['reference']['x'],c['errorToReference'])
                    self.assertLessEqual(c['front'],8.3)
                    if r['tick']:
                        last=run[r['tick']-1]['clients'][name]
                        self.assertAlmostEqual(c['displayX']-last['displayX'],c['displayStep'])

    def test_longer_window_can_avoid_a_reversal(self):
        late=self.runs['late']
        self.assertEqual(late[60]['clients']['A']['initialOffset'],1.6)
        self.assertEqual(late[60]['clients']['B']['initialOffset'],-1.6)
        reverse=[r['tick'] for r in late if (r['clients']['A']['displayStep'] or 0)<0]
        self.assertEqual(reverse,list(range(66,80)))
        self.assertTrue(all(late[t]['clients']['A']['simulationVx']==4 for t in reverse))
        self.assertAlmostEqual(self.report['cases']['late']['clients']['A']['retreatMetres'],
                               .30787037037037)
        longer=self.runs['long']
        self.assertTrue(all((r['clients']['A']['displayStep'] or 0)>=0 for r in longer))
        self.assertTrue(late[84]['finished'])
        self.assertFalse(longer[84]['finished'])
        self.assertEqual(longer[84]['clients']['A']['errorToReference'],.8)
        self.assertTrue(longer[108]['finished'])
        self.assertEqual(longer[108]['clients']['A']['displayX'],6.4)
        for k in range(60,m.END+1):
            self.assertEqual(late[k]['packet'],longer[k]['packet'])
            self.assertEqual(late[k]['target'],longer[k]['target'])

    def test_only_reference_owns_contacts(self):
        for case,run in self.runs.items():
            self.assertEqual([r['tick'] for r in run if r['reference']['gateNow']],[42])
            self.assertEqual([r['tick'] for r in run if r['reference']['wallNow']],[132])
            self.assertEqual(run[42]['reference']['front'],2.3)
            self.assertEqual(run[42]['reference']['vx'],4.)
            self.assertEqual(run[131]['reference']['vx'],4.)
            for r in run[132:]:
                self.assertEqual((r['reference']['x'],r['reference']['vx']),(8.,0.))
                self.assertTrue(r['reference']['atWall'])
            self.assertFalse(run[92]['reference']['atWall'])
            self.assertEqual(run[92]['clients']['A']['predictedX'],8.)
            for c in self.report['cases'][case]['clients'].values():
                self.assertEqual(c['visibleWall'],132)
        s=self.report['cases']['blend']
        self.assertEqual([s['clients'][name]['firstVisibleGate'] for name in ('A','B')],[34,45])
        self.assertEqual(s['gateDisplay'],dict(A=2.3,B=1.7))
        self.assertIsNone(self.runs['late'][42]['packet'])

    def test_errors_and_json(self):
        for tick in (True,17.5,-1,151):
            with self.assertRaises(ValueError):
                m.frame('snap',tick)
        for case in ('missing',None,False,[]):
            with self.assertRaises(ValueError):
                m.frame(case,10)
        self.assertEqual(json.loads(json.dumps(self.report,allow_nan=False)),m.report())
        self.assertFalse(self.report['gameInternals'] or self.report['measuredNetwork'])
        for case in m.CASES:
            self.assertEqual(json.loads(json.dumps(self.runs[case],allow_nan=False)),self.runs[case])
        f=m.frame('late',68)
        f['clients']['A']['displayX']=0
        self.assertNotEqual(m.frame('late',68),f)


if __name__=='__main__':
    unittest.main()
