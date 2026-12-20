import json
import math
import unittest

import rope156 as m


def energy(p):
    return m.G*p['y']+(p['vx']**2+p['vy']**2)/2


class Sling(unittest.TestCase):
    def test_lengths_same_angle_but_different_start(self):
        a,b=m.frame('manual',0),m.frame('short',0)
        self.assertEqual((a['length'],b['length']),(3.,2.))
        self.assertEqual(a['angle'],b['angle'])
        self.assertAlmostEqual(a['x'],-2.4)
        self.assertAlmostEqual(b['x'],-1.6)
        self.assertAlmostEqual(a['y'],2.4)
        self.assertAlmostEqual(b['y'],3.)
        self.assertLess(m.frame('manual',48)['angle'],0)
        self.assertGreater(m.frame('short',48)['angle'],0)

    def test_mirrored_pins_keep_initial_position(self):
        for t in range(m.END+1):
            a,b=m.frame('manual',t),m.frame('otherHook',t)
            self.assertAlmostEqual(a['x']+b['x'],-4.8)
            self.assertAlmostEqual(a['vx'],-b['vx'])
            for k in ('length','y','vy','phase'):
                self.assertEqual(a[k],b[k])
            if t==0:
                self.assertAlmostEqual(a['x'],b['x'])
                self.assertNotEqual(a['pinX'],b['pinX'])

    def test_fixed_pivot_energy_and_release_direction(self):
        for name in ('manual','early','late','short','otherHook'):
            e=energy(m.frame(name,0))
            for t in range(m.END+1):
                self.assertAlmostEqual(energy(m.frame(name,t)),e,delta=1e-7)
        for name,xsign,ysign in [('early',1,-1),('manual',1,1),('late',-1,-1)]:
            p=m.release(name)
            self.assertGreater(xsign*p['vx'],0)
            self.assertGreater(ysign*p['vy'],0)
            self.assertAlmostEqual((p['x']-p['pinX'])*p['vx']+(p['y']-m.H)*p['vy'],0.)
        self.assertTrue(m.frame('manual',55)['vy']<0<m.frame('manual',56)['vy'])

    def test_radial_speed_rail_velocity_and_positive_tension(self):
        for name in m.CASES:
            r=m.release(name)
            for t in range(r['tick']+1):
                p=r if t==r['tick'] else m.frame(name,t)
                x,y=p['x']-p['pinX'],p['y']-m.H
                L=p['length']
                self.assertGreater(p['tension'],0.)
                self.assertAlmostEqual(math.hypot(x,y),L)
                vx,vy=p['vx']-p['pinV'],p['vy']
                self.assertAlmostEqual((x*vx+y*vy)/L,p['lengthRate'])
                self.assertAlmostEqual((x*vy-y*vx)/L,p['tangent'])
                self.assertAlmostEqual(p['tangent'],p['omega']*L)
        p=m.release('winding')
        self.assertAlmostEqual(p['lengthRate'],-1.40625)
        self.assertGreater(math.hypot(p['vx'],p['vy']),p['tangent'])
        self.assertAlmostEqual(m.frame('rail',36)['pinV'],1.40625)
        with self.assertRaises(ValueError):
            m._rates(m.BASE,0,math.pi,0)
        with self.assertRaises(ValueError):
            m._rates(m.Rig(length=0),0,0.,0.)

    def test_reel_and_rail_are_distinct_motors(self):
        for t in range(67):
            a,b=m.frame('reel',t),m.frame('rail',t)
            self.assertEqual((a['pinX'],a['pinV']),(0.,0.))
            self.assertEqual((b['length'],b['lengthRate']),(3.,0.))
            self.assertAlmostEqual(3.-a['length'],b['pinX'])
            if t<=6 or t==66:
                self.assertEqual((a['lengthRate'],b['pinV']),(0.,0.))
        self.assertEqual(m.release('reel')['length'],2.25)
        self.assertEqual(m.release('rail')['pinX'],.75)
        self.assertGreater(energy(m.release('reel')),energy(m.frame('reel',0)))
        self.assertAlmostEqual(m.crossing('reel')['x'],5.518158,places=5)
        self.assertAlmostEqual(m.crossing('rail')['x'],4.860682,places=5)

    def test_commanded_work_matches_energy_change(self):
        # P = tension force dotted with inertial velocity. The winch supplies
        # energy, and motion of a support can add or remove energy.
        for case in ('reel','rail','auto'):
            samples=[m.frame(case,k) for k in range(66)]+[m.release(case)]
            power=[-s['tension']*(s['lengthRate']+math.sin(s['angle'])*s['pinV']) for s in samples]
            work=(power[0]+power[-1]+4*sum(power[1:-1:2])+2*sum(power[2:-1:2]))/(3*m.HZ)
            self.assertAlmostEqual(work,energy(samples[-1])-energy(samples[0]),delta=1e-4)

    def test_detachment_no_impulse_and_continuous_plane_crossing(self):
        for name in m.CASES:
            s=m.release(name)
            k=s['tick']
            before,now,after=(m.frame(name,t) for t in (k-1,k,k+1))
            self.assertTrue(before['attached'] and not now['attached'])
            self.assertTrue(now['justReleased'] and not after['justReleased'])
            self.assertEqual(now['tension'],0.)
            self.assertIsNone(now['angle'])
            for key in ('x','y','vx','vy'):
                self.assertEqual(s[key],now[key])
            self.assertAlmostEqual(after['vx'],now['vx'])
            self.assertAlmostEqual(after['vy'],now['vy']-m.G/m.HZ)
            end=m.crossing(name)
            first=end['firstTick']
            self.assertTrue(first-1<end['at']<=first<=m.END)
            dt=(end['at']-k)/m.HZ
            self.assertAlmostEqual(s['y']+dt*s['vy']-.5*m.G*dt*dt,0.)
            self.assertAlmostEqual(s['x']+dt*s['vx'],end['x'])
            self.assertGreater(m.frame(name,first-1)['y'],0.)
            self.assertTrue(m.frame(name,first)['justCrossed'])
            self.assertFalse(m.frame(name,first+1)['justCrossed'])
            self.assertEqual(m.frame(name,m.END)['x'],end['x'])
            self.assertEqual(m.frame(name,m.END)['y'],0.)
            self.assertLess(end['vy'],0.)
        self.assertEqual(m.crossing('early')['firstTick'],60)
        self.assertEqual(m.crossing('manual')['firstTick'],107)

    def test_assistance_compares_real_candidates_without_post_release_steering(self):
        for t in range(7):
            a,b=m.frame('manual',t),m.frame('auto',t)
            for k in ('x','y','vx','vy','pinX','angle','length'):
                self.assertEqual(a[k],b[k])
        self.assertEqual(m.release('manual')['tick'],m.release('auto')['tick'])
        options=m.options()
        self.assertEqual([row['wind'] for row in options],[0.,.25,.50,.75])
        self.assertEqual([round(row['x'],3) for row in options],[3.807,4.467,5.068,5.518])
        winner=min(options,key=lambda q:abs(q['x']-m.TARGET))
        self.assertEqual(winner['wind'],.5)
        self.assertEqual(m.crossing('auto')['x'],winner['x'])
        self.assertTrue(m.crossing('auto')['inside'])
        self.assertFalse(m.crossing('manual')['inside'])
        for t in range(66,122):
            self.assertEqual(m.frame('auto',t)['vx'],m.release('auto')['vx'])

    def test_integrator_convergence_and_json(self):
        for name in m.CASES:
            r=m._rig(name)
            for row,fine in zip(m._path(r),m._path(r,8),strict=True):
                for x,y in zip(row,fine):
                    self.assertAlmostEqual(x,y,delta=1e-8)
        r=m.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        self.assertEqual(set(r['cases']),set(m.CASES))
        for t in (-1,True,1.5,m.END+1):
            with self.assertRaises(ValueError):
                m.frame('manual',t)
        with self.assertRaises(ValueError):
            m.frame('invalid',1)


if __name__=='__main__':
    unittest.main()
