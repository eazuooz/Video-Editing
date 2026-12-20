"""No scenes or assets. Independent metric, projection and clipping checks."""
import json
import math
import unittest

import gate197 as m


class Gate(unittest.TestCase):
    def close(self,a,b):
        self.assertEqual(len(a),len(b))
        for actual,expected in zip(a,b):
            self.assertAlmostEqual(actual,expected,places=10)

    def test_relative_basis_and_inverse(self):
        self.close(m.transfer(m.A.origin),m.B.origin)
        self.close(m.turn(m.A.normal),[-v for v in m.B.normal])
        self.close(m.turn(m.A.right),[-v for v in m.B.right])
        self.close(m.turn(m.A.up),m.B.up)
        self.close(m.turn((0,0,0)),(0,0,0))
        self.assertNotEqual(m.transfer((0,0,0)),m.turn((0,0,0)))
        for p in ((3,-.3,4),(.4,1.5,0),(-1,2,1),(0,0,-3)):
            self.close(m.transfer(m.transfer(p),m.B,m.A),p)
            self.close(m.turn(m.turn(p),m.B,m.A),p)
            self.assertAlmostEqual(math.dist(m.transfer(p),m.B.origin),math.dist(p,m.A.origin))
            self.assertAlmostEqual(math.hypot(*m.turn(p)),math.hypot(*p))
        self.close(m.turn(m.X),(0,0,-1))
        self.close(m.turn(m.Z),(math.cos(math.pi/6),.5,0))

    def test_linked_ray_and_parallax(self):
        for eye in (-2,-1.2,0,1.2,2):
            for target in ((0,0,3),(.2,1.,1.5),(-1.,-.5,0.),(.1,-.6,2)):
                f=m.sight(eye,target)
                self.close(m.project(f['camera'],f['proxy']),f['pixel'])
                self.close(m.project(f['camera'],f['entryHit'])[:2],f['pixel'][:2])
                self.close(m.project(f['virtual'],f['exitHit'])[:2],f['pixel'][:2])
                self.close(m.transfer(f['entryHit']),f['exitHit'])
                for k in ('right','up','forward'):
                    self.close(m.turn(f['camera'][k]),f['virtual'][k])
        self.close([m.sight(x)['pixel'][0] for x in (-1.2,0,1.2)],[440,540,640])
        self.close([m.sight(x)['entryHit'][0] for x in (-1.2,0,1.2)],[-.6,0,.6])

    def test_cut_outside_and_behind_exit(self):
        for p in ((2,0,3),(-2,0,3),(0,-3,3),(0,3,3),(1,1.5,0)):
            self.assertTrue(m.sight(target=p)['visible'])
        for p in ((2.001,0,3),(-2.01,0,3),(0,3.01,3),(0,-3.1,3)):
            f=m.sight(target=p)
            self.assertEqual(f['cut'],'wall')
            self.assertTrue(all(0<=u<1080 for u in f['pixel'][:2]))
        q=m.sight(target=(0,0,-1))
        self.close(q['pixel'][:2],[540,540])
        self.assertEqual(q['cut'],'behindExit')
        self.assertIsNone(q['entryHit'])
        self.assertIsNone(m.project(m.camera(m.X),(-1,0,-3)))

    def test_one_body_no_duplicate_marks_at_exact_plane(self):
        times=[]
        for k in range(97):
            f=m.frame(k)
            pieces=f['slices']
            self.assertEqual(sum(a['lengthCm'] for a in pieces),120)
            self.assertEqual(len(pieces),2 if 36<k<60 else 1)
            self.assertEqual(sorted(p for a in pieces for p in a['marks']),list(range(1,7)))
            self.assertEqual(f['owner'],'A' if k<48 else 'B')
            if f['handoff']:
                times.append(k)
            for a in pieces:
                self.assertEqual(a['lengthCm'],a['hiCm']-a['loCm'])
                self.assertGreater(a['lengthCm'],0)
                if a['side']=='A':
                    self.assertLessEqual(f['centreCm']+a['hiCm'],0)
                else:
                    self.assertGreaterEqual(f['centreCm']+a['loCm'],0)
                for i in a['marks']:
                    self.assertEqual(a['side']=='B',f['centreCm']+m.MARKS[i-1]>=0)
            if len(pieces)==2:
                self.assertEqual(pieces[0]['hiCm'],pieces[1]['loCm'])
        self.assertEqual(times,[48])
        self.assertEqual(m.frame(38)['slices'][1]['marks'],[1])
        self.assertEqual([a['marks'] for a in m.frame(48)['slices']],[[4,5,6],[1,2,3]])

    def test_mount_continuity_and_inclined_motor_motion(self):
        for k in range(97):
            f=m.frame(k)
            self.assertAlmostEqual(math.hypot(*f['velocity']),3.)
            self.close(f['velocity'],[3*v for v in f['forward']])
            self.close(f['eye']['eye'],[a+.75*b for a,b in zip(f['position'],f['up'])])
            destination=m.linked(f['eye']) if k<48 else f['eye']
            self.close(destination['eye'],f['virtual']['eye'])
            self.close(destination['forward'],f['virtual']['forward'])
            if k:
                previous=m.frame(k-1)
                last=previous['position']
                if k==48:
                    last=m.transfer(last)
                self.close([(x-y)*60 for x,y in zip(f['position'],last)],f['velocity'])
                self.assertAlmostEqual(math.dist(f['virtual']['eye'],previous['virtual']['eye']),.05)
        self.close(m.frame(48)['velocity'],[3*math.sqrt(.75),1.5,0])
        self.assertAlmostEqual(m.frame(96)['position'][1]-m.frame(48)['position'][1],1.2)

    def test_clearance_uses_entire_body_not_just_the_centre(self):
        for sign in (-1,1):
            self.assertTrue(m.fits(sign*70,200))
            self.assertFalse(m.fits(sign*71,200))
            self.assertTrue(m.fits(sign*20,100))
            self.assertFalse(m.fits(sign*21,100))
        self.assertTrue(m.fits(0,60))
        self.assertFalse(m.fits(0,59))
        self.assertLess(40,100/2)
        for w in (0,100,139):
            for k in (0,35,36,37,48,96):
                f=m.frame(k,w)
                self.assertEqual(f['stopped'],k>=36)
                self.assertEqual(f['centreCm'],min((k-48)*5,-60))
                self.assertEqual(f['velocity'][2],3 if k<36 else 0)
                self.assertEqual(f['owner'],'A')
                self.assertFalse(f['handoff'])
                self.assertEqual(len(f['slices']),1)
        self.assertEqual(m.frame(96,140)['owner'],'B')

    def test_invalid_inputs(self):
        for k in (-1,97,1.,False,None):
            self.assertRaises(ValueError,m.frame,k)
        for w in (-1,201,100.,True):
            self.assertRaises(ValueError,m.frame,0,w)
        self.assertRaises(ValueError,m.frame,0,200,-101)
        self.assertRaises(ValueError,m.sight,2.1)
        self.assertRaises(ValueError,m.sight,0,(0,0,math.nan))
        self.assertRaises(ValueError,m.transfer,[1,0])
        self.assertRaises(ValueError,m.turn,[math.inf,0,0])
        self.assertRaises(ValueError,m.camera,m.Z,m.Z,m.Z)
        self.assertRaises(ValueError,m.camera,m.Z,(0,0,2))

    def test_report(self):
        r=m.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        self.assertEqual(r['stoppedAt'],[36,36,None])
        self.assertEqual(r['splitCm'],[[120,0],[115,5],[60,60],[5,115],[0,120]])
        self.assertEqual(r['afterVelocity'],[2.598076,1.5,0.])
        self.assertFalse(r['gameImplementationMeasured'])
