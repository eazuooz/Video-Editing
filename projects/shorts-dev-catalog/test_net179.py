"""Discrete 3D geometry and timing checks for the toy XPBD bench."""
import json
from math import dist, isfinite
import unittest

import net179 as n


class TestNet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results=n.report()

    def test_geometry(self):
        self.assertEqual((len(n.REST),len(n.PINS),len(n.LINKS),len(n.RIM)),(36,20,40,20))
        self.assertEqual(len(set(n.LINKS+n.RIM)),60)
        for a,b in n.EDGES:
            self.assertAlmostEqual(dist(n.REST[a],n.REST[b]),n.L)
            self.assertEqual((a,b) in n.RIM,n.INV[a]+n.INV[b]==0)
        self.assertLess(n.L,2*n.RADIUS)
        self.assertEqual(n.FPS*n.SUB,240)

    def test_cable_sign_and_compliance(self):
        p=[list(q) for q in n.REST]
        p[7][1]-=.06
        j=n._stretch(p,1,7,0.,n.ALPHA['fresh']/n.H**2)
        self.assertLess(j,0)
        self.assertEqual(p[1],list(n.REST[1]))
        gap=dist(p[1],p[7])-n.L
        self.assertAlmostEqual(gap,-j*n.ALPHA['fresh']/n.H**2)
        p[7][1]=p[1][1]-.09
        slack=p[7][:]
        self.assertEqual(n._stretch(p,1,7,0.,1.),0.)
        self.assertEqual(slack,p[7])

    def test_contact_hits_the_middle_of_a_segment(self):
        p=[list(q) for q in n.REST]
        ball=[0.,.09,-.10]
        for i in (14,15):
            self.assertGreater(dist(ball,p[i]),n.R)
        self.assertTrue(n._contact(p,ball,14,15))
        self.assertLess(ball[2],-.10)
        self.assertGreater(p[14][2],0)
        self.assertAlmostEqual(p[14][2],p[15][2])
        self.assertAlmostEqual(p[14][2]-ball[2],n.R)
        self.assertAlmostEqual((ball[2]+.1)/n.BALL_INV+2*p[14][2]/n.INV[14],0)
        self.assertFalse(n._contact(p,[0,.09,-.4],14,15))

    def test_prediction_and_correction(self):
        lengths=[]
        for case in ('stiff','fresh','soft'):
            q=n.tug(case)
            self.assertEqual(n.LINKS[q['edge']],(14,15))
            steps=q['passes']
            self.assertEqual([s['iteration'] for s in steps],list(range(6)))
            self.assertAlmostEqual(steps[0]['length'],.24)
            self.assertEqual(steps[0]['multiplier'],0.)
            self.assertTrue(all(a['length']>b['length'] for a,b in zip(steps,steps[1:])))
            self.assertGreater(steps[-1]['length'],n.L)
            lengths.append(steps[-1]['length'])
        self.assertLess(lengths[0],lengths[1])
        self.assertLess(lengths[1],lengths[2])
        replay=n.probe()
        self.assertEqual(replay['step'],40)
        self.assertEqual(replay['passes'][-1]['points'],n.frame('fresh',10)['points'])
        # Another constraint can push a link apart during a coupled iteration.
        self.assertGreater(replay['passes'][1]['length'],replay['passes'][0]['length'])

    def test_compliance_alone_changes_the_depth(self):
        trials=self.results['trials']
        stiff,fresh,soft=trials['stiff'][0],trials['fresh'][1],trials['soft'][0]
        for q in (stiff,fresh,soft):
            self.assertEqual(q['speed'],4)
            self.assertEqual(q['firstContactStep'],21)
            self.assertEqual(q['breaks'],[])
            self.assertLess(q['finalVz'],0)
        self.assertLess(stiff['peakDepthMm'],fresh['peakDepthMm'])
        self.assertLess(fresh['peakDepthMm'],soft['peakDepthMm'])
        self.assertEqual(round(n.frame('fresh',9)['depth']*1000,2),138.44)

    def test_only_wear_and_cuts_carry(self):
        for shot in range(2,5):
            last=n.frame('repeat',n.END,shot-1)
            start=n.frame('repeat',0,shot)
            self.assertEqual(last['damageNs'],start['damageNs'])
            self.assertEqual(last['broken'],start['broken'])
            self.assertEqual(start['points'],[list(q) for q in n.REST])
            self.assertEqual(start['velocity'],[0,0,n.SPEEDS[shot-1]])
            self.assertFalse(any(n.frame('fresh',0,shot)['damageNs']))
        self.assertEqual(n.frame('repeat',8,3)['points'],n.frame('fresh',8,3)['points'])
        self.assertEqual(n.frame('fresh',10,3)['broken'],[])

    def test_tearing_does_not_prove_passage(self):
        shot=self.results['trials']['repeat'][2]
        self.assertEqual([e['step'] for e in shot['breaks']],[38,38,40,40])
        self.assertTrue(all(e['vz']<0 for e in shot['breaks']))
        self.assertGreater(n.frame('repeat',8,3)['ball'][2],0)
        self.assertLess(n.frame('repeat',9,3)['velocity'][2],0)
        self.assertEqual(n.frame('repeat',9,3)['broken'],[])
        self.assertEqual(n.frame('repeat',10,3)['broken'],[16,17,19,25])
        self.assertEqual(shot['returnStep'],90)
        self.assertIsNone(shot['clearStep'])

    def test_same_speed_different_net(self):
        self.assertEqual(self.results['firstPass'],dict(fresh=None,repeat=4))
        clean=n.frame('fresh',n.END,4)
        self.assertEqual(clean['broken'],[])
        self.assertIsNone(clean['clearStep'])
        self.assertLess(clean['velocity'][2],0)
        before=n.frame('repeat',5,4)
        after=n.frame('repeat',6,4)
        self.assertEqual(before['speed'],clean['speed'])
        self.assertIsNone(before['clearStep'])
        self.assertEqual(after['clearStep'],23)
        self.assertGreater(after['ball'][2]-n.R,after['depth'])
        self.assertLess(max(map(abs,after['ball'][:2]))+n.R,n.SPAN)
        self.assertGreater(after['velocity'][2],0)
        self.assertFalse(set(after['broken']) & set(before['contacts']))

    def test_whole_series(self):
        for case in n.CASES:
            for shot in (range(1,5) if case in ('fresh','repeat') else (2,)):
                prev=None
                for t in range(n.END+1):
                    f=n.frame(case,t,shot)
                    for k in n.PINS:
                        self.assertEqual(f['points'][k],list(n.REST[k]))
                    self.assertTrue(all(isfinite(x) for p in f['points'] for x in p))
                    self.assertEqual(f['broken'],[i for i,d in enumerate(f['damageNs']) if d>=n.LIMIT_NS])
                    if prev:
                        self.assertTrue(all(a<=b for a,b in zip(prev['damageNs'],f['damageNs'])))
                        self.assertFalse(set(prev['broken']) & set(f['contacts']))
                    prev=f

    def test_snapshot_isolation(self):
        self.assertEqual(json.loads(json.dumps(self.results)),self.results)
        n.frame('fresh',0)['points'][1][0]=1
        self.assertEqual(n.frame('fresh',0)['points'][1],list(n.REST[1]))
        n.probe()['passes'].clear()
        self.assertEqual(len(n.probe()['passes']),6)
        n.report()['trials']['repeat'][2]['breaks'].clear()
        self.assertEqual(n.report(),self.results)
        for args in [('repeat',False),('fresh',-1),('x',0),('soft',0,3),('fresh',0,0),('fresh',43)]:
            self.assertRaises(ValueError,n.frame,*args)


if __name__=='__main__':
    unittest.main()
