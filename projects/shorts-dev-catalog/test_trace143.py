"""Small offline checks for the articulated tracing experiment."""
import json
from math import dist
import unittest

import trace143 as m


def decode(spans):
    return {(x,y) for y,a,b in spans for x in range(a,b)}


class Motion(unittest.TestCase):
    def test_clock_and_limits(self):
        for key,t in [('source',-1),('source',61),('actor',0),('keys',.5),('aligned',True)]:
            with self.assertRaises(ValueError):
                m.frame(key,t)
        self.assertEqual(m.HZ,m.END)
        self.assertEqual(m.frame('source',0)['phase'],'dip')
        self.assertEqual(m.frame('source',60)['phase'],'settle')

    def test_fixed_lengths_in_3d(self):
        for kind in m.TIMES:
            for t in range(61):
                rig=m.frame(kind,t)['joints']
                self.assertAlmostEqual(dist(rig['hip'],rig['chest']),32)
                self.assertAlmostEqual(dist(rig['chest'],rig['head']),14)
                for side in ('near','far'):
                    for a,b,r in [('Hip','Knee',33),('Knee','Ankle',33),('Shoulder','Elbow',21),
                                  ('Elbow','Hand',19),('Heel','Toe',13)]:
                        self.assertAlmostEqual(dist(rig[side+a],rig[side+b]),r)
                self.assertLess(rig['nearAnkle'][2],rig['farAnkle'][2])
                for a,b,r in m.RODS:
                    self.assertGreaterEqual(min(rig[a][1],rig[b][1])-r,0)

    def test_planted_feet_and_horizontal_travel(self):
        for t in range(61):
            f=m.frame('source',t)
            ground=t<=15 or t>=45
            self.assertEqual(f['contact'],[ground,ground])
            self.assertEqual(f['floorPixels']>0,ground)
            for side,j in [('near',0),('far',1)]:
                self.assertAlmostEqual(f['joints'][side+'Toe'][1]-4,f['soleHeights'][j])
                if ground:
                    self.assertEqual(f['joints'][side+'Ankle'][0],(9 if j==0 else -9)+(90 if t>=45 else 0))
        self.assertEqual([m.frame('source',t)['event'] for t in (15,16,30,44,45)],
                         ['lastContact',None,'apex',None,'landing'])

    def test_ballistic_interval_and_landing_dip(self):
        for t in range(15,46):
            x,y,z=m.frame('source',t)['joints']['hip']
            seconds=(t-15)/60
            self.assertAlmostEqual(x,180*seconds)
            self.assertAlmostEqual(y,66+240*seconds-480*seconds**2)
            self.assertEqual(z,0)
        self.assertEqual([m.frame('source',t)['hipHeight'] for t in (5,15,30,45,55)],[46,66,96,66,46])

    def test_same_budget_and_exact_sampled_poses(self):
        self.assertEqual(len(m.KEYS),len(m.MISSED))
        for kind in ('keys','missed'):
            self.assertEqual([t for t in range(61) if m.frame(kind,t)['sampled']],list(m.TIMES[kind]))
            for t in m.TIMES[kind]:
                f=m.frame(kind,t)
                self.assertEqual(f['joints'],m.frame('source',t)['joints'])
                self.assertEqual(f['missing']+f['extra'],0)
        # Even with the important contacts present the flight is interpolated.
        self.assertNotEqual(m.frame('keys',22)['hipHeight'],m.frame('source',22)['hipHeight'])

    def test_missing_contacts_and_peak(self):
        for kind,expected in [('source',[15,30,45]),('missed',[12,24,55]),('keys',[15,30,45])]:
            rows=[m.frame(kind,t) for t in range(61)]
            self.assertEqual([f['tick'] for f in rows if f['event']],expected)
            self.assertEqual(max(rows,key=lambda f:f['hipHeight'])['tick'],expected[1])
            self.assertTrue(all(all(f['contact'])==(f['tick']<=expected[0] or f['tick']>=expected[2])
                                for f in rows))
        f=m.frame('missed',15)
        self.assertAlmostEqual(f['soleHeights'][0],8.4)
        self.assertAlmostEqual(m.frame('missed',30)['hipHeight'],86.4)
        self.assertEqual(m.frame('missed',45)['contact'],[False,False])


class Sheet(unittest.TestCase):
    def test_grid_projection_and_rod_ends(self):
        self.assertEqual(m.project([m.LEFT,0,3]),[0,m.FLOOR])
        self.assertEqual(m.project([0,10,-8]),m.project([0,10,8]))
        self.assertLess(m.project([20,10,0])[1],m.project([20,0,0])[1])
        for t in m.KEYS:
            f=m.frame('source',t)
            cells=decode(f['spans'])
            for point in f['joints'].values():
                x,y=m.project(point)
                self.assertIn((int(x),int(y)),cells)

    def test_index_bounds_and_exclusive_run_ends(self):
        for name in m.CASES:
            for t in range(61):
                f=m.frame(name,t)
                for key in ('spans','weakSpans'):
                    prev=None
                    for y,a,b in f[key]:
                        self.assertTrue(0<=a<b<=m.WIDTH and 0<=y<m.HEIGHT)
                        self.assertTrue(prev is None or prev<(y,a))
                        prev=(y,b)
                self.assertEqual(sum(b-a for y,a,b in f['spans']),f['white'])
                self.assertEqual(len(decode(f['spans'])),f['white'])

    def test_registration_is_not_recentering(self):
        for t in range(61):
            original=m.frame('source',t)
            moved=m.frame('shifted',t)
            fixed=m.frame('aligned',t)
            self.assertEqual(moved['joints'],fixed['joints'])
            self.assertEqual(original['joints'],fixed['joints'])
            self.assertEqual(original['spans'],fixed['spans'])
            self.assertEqual(m.align(decode(moved['spans']),moved['measuredPin']),decode(original['spans']))
        self.assertEqual(m.frame('shifted',30)['measuredPin'],[13,4])
        self.assertNotEqual(m.frame('aligned',15)['spans'],m.frame('aligned',45)['spans'])
        with self.assertRaises(ArithmeticError):
            m.align({(0,0)},[20,8])

    def test_restore_without_changing_physical_contact(self):
        for t in range(61):
            original=m.frame('source',t)
            faded=m.frame('faded',t)
            fixed=m.frame('restored',t)
            self.assertEqual(faded['contact'],original['contact'])
            self.assertLess(faded['white'],original['white'])
            self.assertEqual(fixed['spans'],original['spans'])
            self.assertEqual(decode(faded['weakSpans'])-decode(fixed['spans']),m.SPECK)
        for t in (15,45):
            self.assertEqual([m.frame(k,t)['floorPixels'] for k in ('faded','restored')],[0,18])

    def test_cleanup_can_fail_on_isolation_or_attached_noise(self):
        # The input contains no template for a person or model.
        tones={(9,9):200,(10,9):110,(11,9):100,(11,10):90,(12,10):89,(12,11):110}
        self.assertEqual(m.recover(tones),{(9,9),(10,9),(11,9),(11,10)})
        self.assertEqual(m.recover({(0,0):110}),set())
        self.assertEqual(m.recover({(0,0):128,(1,0):90}),{(0,0),(1,0)})

    def test_summary_and_native_json(self):
        r=m.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual((r['gravity'],r['flightTravel']),(960,90))
        self.assertEqual(r['motion']['missed']['peakHeight'],91.2)
        self.assertEqual(r['motion']['keys']['maxHipError'],7.467)
        self.assertEqual((r['registration']['stanceDrift'],r['registration']['alignedDrift']),(6,0))
        self.assertEqual(r['registration']['maxAlignedCellError'],0)
        self.assertEqual(r['contour'],dict(noiseCells=3,maxExtra=0,maxMissing=0))
        peak=next(x for x in r['sheets'] if x['tick']==30)
        self.assertEqual((peak['white'],peak['strong'],peak['recovered']),(760,519,760))
        self.assertFalse(r['filmed'] or r['manualTracing'] or r['gameInternals'])
        for name in m.CASES:
            f=m.frame(name,30)
            self.assertEqual(f,json.loads(json.dumps(f,allow_nan=False)))
            f['joints']['head'][0]=1000
            self.assertNotEqual(m.frame(name,30)['joints']['head'][0],1000)


if __name__=='__main__':
    unittest.main()
