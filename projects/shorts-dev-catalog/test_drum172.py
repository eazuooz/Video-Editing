"""Checks for the analytic contact, two clocks and cue schedule."""
from itertools import product
import json
import math
import unittest
import drum172 as d


def frames(case):
    return [d.frame(case,t) for t in range(d.END+1)]


class Drum(unittest.TestCase):
    def test_sphere_disk_contact_including_rim(self):
        p,n=[0.,0.,0.],[-1.,0.,0.]
        self.assertEqual(d.nearest([-.1,0,0],p,n),(p,0.))
        rim,gap=d.nearest([-.08,0,d.RADIUS+.06],p,n)
        self.assertEqual(rim,[0.,0.,d.RADIUS])
        self.assertAlmostEqual(gap,0.)
        self.assertLess(d.nearest([-.09,0,0],p,n)[1],0)
        with self.assertRaises(ValueError):
            d.nearest([.1,0,0],p,n)
        for case,t in product(d.CASES,range(d.END+1)):
            r=d.frame(case,t)
            self.assertAlmostEqual(math.dist(r['bulb'],r['pivot']),d.ARM)
            self.assertAlmostEqual(math.dist(r['center'],r['face']),d.DEPTH/2)
            self.assertAlmostEqual(math.hypot(*r['normal']),1.)
            self.assertLessEqual(math.dist(r['nearest'],r['face']),d.RADIUS+1e-12)
            delta=[a-b for a,b in zip(r['nearest'],r['face'])]
            self.assertAlmostEqual(sum(a*b for a,b in zip(delta,r['normal'])),0.)
            self.assertAlmostEqual(math.dist(r['bulb'],r['nearest'])-d.BALL,r['gap'])
            self.assertGreaterEqual(r['gap'],-1e-12)

    def test_common_approach_and_exact_first_contact(self):
        plain=frames('bare')
        for case in (*d.TRIALS,'late'):
            run=frames(case)
            for t in range(25):
                for field in ('pivot','bulb','center','face','gap'):
                    self.assertEqual(run[t][field],plain[t][field])
            self.assertTrue(all(s['gap']>0 for s in run[:24]))
            self.assertEqual(run[24]['gap'],0.)
            self.assertEqual(run[24]['origin'],[0.,1.24,.12])
            self.assertEqual([r['tick'] for r in run if 'hit' in r['events']],[24])
            self.assertEqual([r['tick'] for r in run if 'award' in r['events']],[24])
            self.assertEqual([r['remaining'] for r in run],[100]*24+[70]*37)
        self.assertGreater(plain[24]['bulb'][0],plain[23]['bulb'][0])
        self.assertAlmostEqual(d.report()['inboundSpeed'],4.914847,6)

    def test_local_hold_is_four_extra_ticks(self):
        run=frames('full')
        self.assertEqual([r['tick'] for r in run if r['held']],[25,26,27,28])
        self.assertEqual([r['tick'] for r in run if r['touching']],[24,25,26,27,28])
        self.assertEqual([r['tick'] for r in frames('bare') if r['touching']],[24])
        self.assertEqual(run[29]['local'],25)
        self.assertGreater(run[29]['gap'],0.)
        for t in range(25,29):
            self.assertEqual(run[t]['local'],24)
            for field in ('bulb','face','center','pitchDeg'):
                self.assertEqual(run[t][field],run[24][field])
            for field in ('clockDeg','particles','cameraOffset'):
                self.assertNotEqual(run[t][field],run[24][field])
            self.assertFalse(run[t]['events'])
        for t in range(29,d.END+1):
            ref=d.frame(('recoil',),t-4)
            for field in ('bulb','center','normal','pitchDeg'):
                self.assertEqual(run[t][field],ref[field])

    def test_recoil_advances_in_attack_direction_then_recovers(self):
        run=frames('full')
        self.assertEqual(max(range(61),key=lambda t:run[t]['center'][0]),34)
        self.assertAlmostEqual(run[34]['center'][0]-run[24]['center'][0],.10)
        self.assertEqual(run[34]['pitchDeg'],-6.)
        self.assertGreater(run[34]['normal'][1],0.)
        self.assertEqual(run[52]['face'],run[24]['face'])
        self.assertTrue(all(r['center'][0]>=d.DEPTH/2 for r in run))
        self.assertTrue(all(r['center']==run[24]['center'] for r in frames('stop')))

    def test_short_independent_visual_cues(self):
        run=frames('full')
        self.assertEqual([r['tick'] for r in run if r['flash']],[24,25,26])
        self.assertEqual([r['tick'] for r in run if any(r['cameraOffset'])],list(range(24,29)))
        self.assertTrue(all(abs(r['cameraOffset'][0])<=.030 for r in run))
        for t,r in enumerate(run):
            self.assertEqual(len(r['particles']),8 if 24<=t<39 else 0)
            if r['particles']:
                self.assertGreater(r['opacity'],0)
                for p in r['particles']:
                    self.assertGreaterEqual(math.dist(p,r['bulb']),d.BALL-1e-10)
        self.assertTrue(all(p==run[24]['origin'] for p in run[24]['particles']))
        self.assertAlmostEqual(run[30]['particles'][0][1],1.24+2.72*.1-4.905*.01)
        self.assertEqual(run[39]['opacity'],0.)
        for a,b in zip(frames('recoil'),frames('camera')):
            for field in ('center','face','bulb','gap','remaining','trail'):
                self.assertEqual(a[field],b[field])

    def test_lagging_goal_and_one_shot_sound_markers(self):
        full,late=frames('full'),frames('late')
        self.assertEqual(full[24]['remaining'],70)
        self.assertEqual(full[32]['trail'],100)
        self.assertEqual(full[33]['trail'],97.5)
        self.assertEqual(full[38]['trail'],85.)
        self.assertEqual(full[44]['trail'],70.)
        self.assertTrue(all(r['remaining']<=r['trail']<=100 for r in full))
        self.assertTrue(all(r['remaining']==r['trail'] for r in frames('camera')))
        for run,t in [(full,24),(late,30)]:
            self.assertEqual([r['tick'] for r in run if 'whoosh' in r['events']],[18])
            self.assertEqual([r['tick'] for r in run if 'drum' in r['events']],[t])
        self.assertAlmostEqual(late[30]['gap'],.1751500941)
        for a,b in zip(full,late):
            self.assertEqual(dict(a,events=[]),dict(b,events=[]))

    def test_near_miss_does_not_trigger_effects(self):
        run=frames('miss')
        self.assertEqual(d.schedule('miss'),dict(whoosh=18))
        self.assertAlmostEqual(min(r['gap'] for r in run),.101172,6)
        for r in run:
            self.assertEqual(r['local'],r['tick'])
            self.assertFalse(r['touching'] or r['held'] or r['flash'] or r['particles'])
            self.assertFalse(any(r['cameraOffset']))
            self.assertIsNone(r['origin'])
            self.assertEqual(r['remaining'],100)

    def test_replay_custom_layers_and_input_checks(self):
        for i,c in enumerate(d.TRIALS):
            self.assertEqual(frames(c),frames(d.LAYERS[:i]))
        self.assertEqual(d.schedule(('sound',)),dict(whoosh=18,hit=24,award=24,drum=24))
        r=d.frame('full',24)
        r['origin'][0]=99
        self.assertEqual(d.frame('full',24)['origin'][0],0.)
        self.assertEqual(d.report(),json.loads(json.dumps(d.report(),allow_nan=False)))
        for c,t in [('other',0),('full',True),('full',-1),('miss',61),('bare',1.5),
                    (('flash','flash'),0),(('noise',),0)]:
            with self.assertRaises(ValueError):
                d.frame(c,t)


if __name__=='__main__':
    unittest.main()
