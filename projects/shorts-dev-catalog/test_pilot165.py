"""CPU-only tests of the articulated sleeve camera, controls, sample guards and story."""
from copy import deepcopy
import json
import math
import unittest

import checks165 as checks
import elbow165 as model
import guide165 as guide
import pilot165 as pilot
import score165 as score


def state(i,t=60):
    return score.expected(score.pose(i,t))


def arm(i,t=60,j=0):
    return state(i,t)['arms'][j]


class RigPilot(unittest.TestCase):
    def test_read_only(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['count'],247)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(s) for s in data.splitlines()],score.poses())
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertTrue(all(s['engine']=='Unity' and 'Unreal' in s['why'] for s in spec['experiments']))
        self.assertTrue(all(not s['confirmed'] for s in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#시푸'))

    def test_pin_and_lift(self):
        self.assertEqual(arm(5),arm(56))
        self.assertAlmostEqual(arm(11)['miss'],10.)
        for t in range(61):
            f=arm(5,t)
            self.assertLess(math.dist(f['joints'][6:],[80,0,0]),1e-7)
            self.assertLess(math.dist(f['screen'][4:6],[899,420]),1e-6)
            self.assertEqual(arm(22,t)['bend'],0)
        self.assertAlmostEqual(arm(5)['joints'][0],16)
        self.assertAlmostEqual(arm(5)['joints'][4],-24)
        self.assertAlmostEqual(arm(22)['lift'],90)
        self.assertEqual(arm(23),arm(24,0))
        self.assertFalse(score.pose(23,60)['sleeve'])
        self.assertTrue(score.pose(24,0)['sleeve'])

    def test_cuff_and_elbow(self):
        for t in range(61):
            a,b=arm(34,t),arm(37,t)
            self.assertEqual(a['joints'],b['joints'])
            self.assertEqual([k for k,(x,y) in enumerate(zip(a['weights'],b['weights'])) if x!=y],[68])
            self.assertEqual([k for k in range(72) if
                              a['vertices'][3*k:3*k+3]!=b['vertices'][3*k:3*k+3]],[68] if t else [])
            self.assertAlmostEqual(a['cuff'],10)
            self.assertAlmostEqual(math.dist(a['screen'][6:8],a['screen'][8:]),90)
        self.assertAlmostEqual(arm(30)['seam'],20)
        self.assertAlmostEqual(arm(32)['seam'],math.sqrt(200))
        low,tick=min((arm(37,t)['cuff'],t) for t in range(61))
        self.assertEqual(tick,8)
        self.assertAlmostEqual(low,9.60829295945)
        self.assertIn(score.pose(37,tick),score.poses())
        self.assertAlmostEqual(arm(40,29)['cuff'],50)
        self.assertEqual(arm(40,30),arm(35))
        self.assertEqual(arm(35),arm(41))

    def test_two_performances(self):
        ticks=[score.pose(i,t)['clock'] for i in range(42,48) for t in range(61)]
        self.assertEqual(sorted(set(ticks)),list(range(61)))
        self.assertEqual(ticks,sorted(ticks))
        self.assertEqual(arm(43)['vertices'],arm(43,j=1)['vertices'])
        self.assertEqual([arm(44,j=j)['bend'] for j in (0,1)],[45,0])
        self.assertEqual(arm(47)['vertices'],arm(47,j=1)['vertices'])
        self.assertEqual(arm(47)['weights'],arm(47,j=1)['weights'])

    def test_accessory_controls_independent(self):
        self.assertEqual(state(12)['controls'],[150,0,0])
        self.assertEqual(state(13)['controls'],[290,0,0])
        self.assertEqual(state(15)['controls'],[240,0,0])
        self.assertEqual(state(16)['controls'],[240,30,0])
        self.assertEqual(state(17)['controls'],[240,30,46])
        self.assertEqual(state(20)['controls'],[150,30,46])
        knee=[state(49,t)['controls'] for t in range(61)]
        self.assertTrue(all(a[2]<b[2] for a,b in zip(knee,knee[1:])))
        self.assertEqual(state(52,0)['controls'],[56,68])
        self.assertEqual(state(52,30)['controls'],[0,68])
        self.assertEqual(state(52,60)['controls'],[0,0])

    def test_safe_areas_and_mobile_labels(self):
        seen=set()
        for i,v in score.VIEWS.items():
            for t in range(61):
                row=score.pose(i,t)
                for j,f in enumerate(state(i,t)['arms']):
                    x,y,s=score.camera(v,j)
                    pts=f['vertices']
                    if row['sleeve']:
                        for a,b in zip(pts[::3],pts[1::3]):
                            self.assertTrue(38<=x+s*a<=1042 and 159<=y-s*b<=921,(i,t,x+s*a,y-s*b))
                    for a,b in zip(f['screen'][::2],f['screen'][1::2]):
                        r=25 if v in (14,15) else 37
                        self.assertTrue(28+r<=a<=1052-r and 150+r<=b<=930-r,(i,t,a,b))
                    if row['pair']:
                        gap=math.dist(f['screen'][6:8],f['screen'][8:])
                        self.assertAlmostEqual(gap,s*f['seam' if row['pair']==1 else 'cuff'])
                        self.assertGreater(gap*375/1080,30)
                for lang in ('ko','en'):
                    key=(lang,guide.words(row,lang),tuple(guide.baylabels(row,lang)))
                    if key in seen:
                        continue
                    seen.add(key)
                    boxes=[]
                    for word,x,y,face,_ in guide.layout(row,lang):
                        a,b,c,d=face.getbbox(word)
                        left,top,right,bottom=x+a,y+b,x+c,y+d
                        self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                        self.assertGreaterEqual(face.size*375/1080,12.8)
                        if len(boxes)<3:
                            self.assertTrue(bottom<150 or top>930)
                        else:
                            self.assertTrue(top>169 and bottom<(240 if v==17 else 330))
                        for l,u,h,w in boxes:
                            self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                        boxes.append((left,top,right,bottom))
        self.assertGreater(90*375/1080,31)

    def test_camera_and_masks_fail_closed(self):
        r=score.pose(37,60)
        rec=dict(pose=r,frame=0,parcels=1,orientation=1,cx=0,cz=0,elevation=90,span=1080,
                 seconds=1.,state=score.expected(r),pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('paint','left','right','top','bottom')})
        _,issues=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Mask coverage','Bone colour','Edge dots','Projected marker'}<={x[1] for x in issues})
        for k in ('weights','vertices','screen','joints'):
            bad=deepcopy(rec)
            bad['state']['arms'][0][k][-1]+=1
            with self.assertRaises(AssertionError):
                checks.assess(r,0,bad,model.report())
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)

    def test_missing_transition_and_invalid_inputs(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):j for j,r in enumerate(rows)}
        hashes={f'{j:05}.png':'same' for j in range(len(rows))}
        logs=[dict(state=score.expected(r),orientation=1) for r in rows]
        flags=[]
        result=checks.comparisons(ids,logs,hashes,flags)
        self.assertEqual(result['changed'],[68])
        self.assertIn([40,'Assignment correction missing'],flags)
        for i,t in ((1,0),(57,0),(6,False),(5,5.5),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for change in (dict(clock=0),dict(view=15),dict(modes=[0]),dict(sleeve=False),dict(pair=0)):
            with self.assertRaises(ValueError):
                score.expected(dict(score.pose(37,60),**change))


if __name__=='__main__':
    unittest.main()
