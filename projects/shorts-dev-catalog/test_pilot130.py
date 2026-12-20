"""CPU-only contracts. Synthetic mask boxes stay in memory and cannot be submitted."""
import json
import re
import unittest
from unittest.mock import patch
import checks130 as checks
import guide130 as guide
import pilot130 as pilot
import remote130 as model
import score130 as score


def end(i):
    return checks.validate_pose(score.pose(i,60))


def fixture(row,n):
    """Arbitrary in-memory surfaces to exercise malformed and absent cases."""
    v = row['view']
    cx,span = score.camera(v)
    r = score.expected(row)
    counts = checks.mask_minima(row,r)
    counts[0] = 1080**2-sum(counts[1:])
    q = dict(frame=n,pose=row,state=r,orientation=1,pillars=2,cx=cx,cz=0,span=span,
             elevation=62,seconds=row['clock']/60,pixels=counts,
             safe=[1024*780-sum(counts[1:])]+counts[1:],left=[],top=[],right=[],bottom=[])
    for tag,count in enumerate(counts):
        a,b,c,d = 28,150,1051,929
        if not count:
            a=b=1080
            c=d=-1
        elif tag==0:
            a=b=0
            c=d=1079
        elif tag in (3,4,6,7,8,9,10):
            b = 250 if tag in (3,6,8) else 660
            d = b+149
            if tag in (3,4):
                lo,hi = checks.edges(v,r,tag)
                a,c = round(lo),round(hi)-1
            if tag in (6,7):
                x = round(checks.project(v,r['tap']))
                a,c = x-5,x+4
        elif tag==5:
            a = round(checks.project(v,1500))
        elif tag==13:
            x = round(checks.project(v,r['ux']) if v==5 else
                      540+1080*.054*(r['active']-r['first']-6))
            a,c = x-14,x+13
        for key,value in zip(('left','top','right','bottom'),(a,b,c,d),strict=True):
            q[key].append(value)
    return q


class TestPilot(unittest.TestCase):
    def test_preflight_no_staging(self):
        with patch('native_square.capture',side_effect=AssertionError('no capture')), \
             patch('native_square.write_once',side_effect=AssertionError('read only')):
            key,cfg,settings,data = pilot.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertIn(b'/LightPillarC_1.fbx\n',settings)
        self.assertEqual([json.loads(l) for l in data.splitlines()],score.poses())
        self.assertFalse(cfg['gameSelected'] or cfg['gameplayIncluded'] or cfg['measuredNetwork'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertEqual(cfg['count'],len(score.poses()))

    def test_pins_reject_changed_input(self):
        with patch.object(pilot,'PLAN','0'*64), self.assertRaises(AssertionError):
            pilot.prepare()
        with patch.object(pilot.model,'report',return_value={}), self.assertRaises(AssertionError):
            pilot.prepare()

    def test_pose_limits(self):
        for i,t in ((1,0),(34,20),(59,0),(9,False),(4,-1),(10,61),(10.0,6)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        with self.assertRaises(ValueError):
            checks.validate_pose({**score.pose(10,0),'clock':12})
        with self.assertRaises(ValueError):
            guide.titles(score.pose(10,0),'de')

    def test_both_guides_every_tick(self):
        for i in score.VIEWS:
            for t in range(61):
                row = score.pose(i,t)
                checks.validate_pose(row)
                for lang in ('ko','en'):
                    for j,(s,x,y,face,_) in enumerate(guide.layout(row,lang)):
                        a,b,c,d = face.getbbox(s)
                        self.assertGreaterEqual(face.size,38)
                        self.assertTrue(50<=x+a<x+c<=1030)
                        self.assertTrue(j*930<=y+b<y+d<=j*930+150)

    def test_every_transition(self):
        rows = score.poses()
        self.assertEqual(set(score.VIEWS),set(range(1,61))-{1,2,33,34,59,60})
        self.assertEqual({v for i,t in score.KEYS for v in [score.VIEWS[i]]},set(range(1,19)))
        for v in score.START:
            clocks = {p['clock'] for p in rows if p['view']==v}
            lo,_,_,hi = score.BOUNDS[v-1]
            self.assertEqual(clocks,set(range(lo,hi+1)))
        self.assertEqual({score.expected(p)['upper'] for p in rows if p['view']==9},set(range(25,35)))

    def test_positions_and_ticks(self):
        self.assertEqual([end(8)[k] for k in ('latest','live','ux')],[27,1500,600])
        for i in (11,14):
            self.assertEqual((end(i)['movedTop'],end(i)['movedBottom']),(4,12))
        self.assertEqual([end(17)[k] for k in ('left','right','shown','ux')],[24,27,25,0])
        self.assertEqual((end(20)['upper'],end(20)['lower']),(25,31))
        self.assertEqual([end(i)['lx'] for i in (21,22,23)],[2100,2400,2700])
        self.assertEqual(end(26)['lx']-end(26)['ux'],1.5*1800)
        self.assertEqual(end(26)['bottomHit'],0)
        self.assertEqual(end(32)['award'],1)
        self.assertEqual({end(i)['lx'] for i in range(27,33)},{2700})

    def test_cover_order_and_static_boundary(self):
        self.assertEqual([end(i)['hidden'] for i in (35,36,37,38)],[0,0,1,1])
        lo,hi = checks.edges(11,end(36),4)
        self.assertAlmostEqual(hi-lo,108/3.35)
        self.assertIsNone(checks.edges(11,end(37),4))
        self.assertEqual(end(37)['decided'],0)
        self.assertEqual([end(40)[k] for k in ('receipt','age','award')],[34,9,1])
        self.assertTrue(model.trial(tap=.3)['awarded'])
        self.assertFalse(model.trial(tap=.3001)['awarded'])

    def test_late_expired_and_turn(self):
        self.assertEqual([end(43)[k] for k in ('upper','lower','held','right')],[25,24,1,-1])
        self.assertEqual([end(46)[k] for k in ('pressedAt','age','tap','award')],[24,10,-300,1])
        self.assertEqual([end(49)[k] for k in ('first','active','lower','decided')],[25,25,25,0])
        self.assertEqual([end(52)[k] for k in ('first','lower','age','expired','award')],[26,-1,13,1,0])
        self.assertEqual([end(58)[k] for k in ('ux','tap','lx','topHit','bottomHit','award')],
                         [-400,-1200,0,1,0,0])
        self.assertGreater((checks.project(18,-1230)-checks.edges(18,end(58),3)[0])*375/1080,4)

    def test_masks_and_sequence(self):
        rows = score.poses()
        frames = [fixture(row,i) for i,row in enumerate(rows)]
        ids = {(r['id'],r['tick']):i for i,r in enumerate(rows)}
        flags = []
        for i,t in enumerate(frames):
            _,issues = checks.assess(rows[i],i,t,model.report())
            self.assertFalse(issues,(i,issues))
        keys = {f'{n:05}.png':n for n in range(len(rows))}
        checks.comparisons(ids,frames,keys,flags)
        self.assertFalse(flags)
        keys[f"{ids[37,60]:05}.png"] = ids[36,60]
        checks.comparisons(ids,frames,keys,flags)
        self.assertTrue(flags)

    def test_bad_masks_or_state(self):
        row = score.pose(58,60)
        t = fixture(row,0)
        t['left'][3] += 4
        self.assertTrue(checks.assess(row,0,t,model.report())[1])
        t['state']['award'] = 1
        with self.assertRaises(ValueError):
            checks.assess(row,0,t,model.report())
        t = fixture(row,0)
        t['pixels'][1] += 1
        with self.assertRaises(ValueError):
            checks.assess(row,0,t,model.report())

    def test_compatible_trace_fields(self):
        def source(name):
            return (pilot.P/(name+'.txt')).read_text('utf-8')
        for name in pilot.staged:
            s = source(name)
            self.assertEqual(s.count('{'),s.count('}'))
            self.assertNotIn('Walk128',s)
        text = source('Scene130.cs').split('class Reading {')[1].split('}')[0]
        keys = {k for decl in re.findall(r'public int ([a-zA-Z,]+);',text) for k in decl.split(',')}
        self.assertEqual(keys,set(end(58)))
        entry = source('Pilot130.cs')
        self.assertIn('orientation, pillars;',entry)
        self.assertIn('TAP130_KEY',entry)
        self.assertIn('Assets/Editor/Table130.shader',entry)
        self.assertIn('/work/tap130-',entry)


if __name__=='__main__':
    unittest.main()
