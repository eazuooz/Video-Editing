"""No rendering or approvals. Verify the native tank pilot's independent contracts."""
import itertools
import json
import math
import unittest

import axis158 as model
import checks158 as checks
import guide158 as guide
import pilot158 as pilot
import score158 as score


def state(i,t=60):
    return score.expected(score.pose(i,t))['vessels']


class TankPilot(unittest.TestCase):
    def test_readonly_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertEqual(cfg['count'],206)
        self.assertEqual([json.loads(r) for r in data.splitlines()],score.poses())
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertIn(plan['game'],plan['title'].split('#')[0])
        self.assertTrue(plan['title'].endswith('#'+plan['game']))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(all(not v['confirmed'] for v in plan['gameCandidates'].values()))
        self.assertTrue(all(v['engine']=='Unity' and 'Unreal' in v['why'] for v in plan['experiments']))

    def test_swap_and_continuous_turn(self):
        samples={(r['id'],r['tick']):r for r in score.poses()}
        for i in (4,16):
            self.assertEqual([samples[i,q]['clock'] for q in (29,30)],[59,60])
            a,b=[state(i,t)[0] for t in (29,30)]
            self.assertEqual([a['local'],b['local']],[[3,2,6],[3,6,2]])
            for key in ('posts','points','normal','angle','gap','volume'):
                self.assertEqual(a[key],b[key])
        seq=[score.pose(i,t)['clock'] for i in (36,37,38) for t in range(61)]
        self.assertEqual(sorted(set(seq)),list(range(121)))
        self.assertEqual(seq,sorted(seq))
        for i in (36,37):
            self.assertEqual(state(i,60),state(i+1,0))
        self.assertEqual([state(i)[0]['contacts'] for i in (36,37,38)],[0,0,4])
        self.assertEqual(state(37,30)[0]['angle'],-45)
        self.assertEqual(state(38)[0]['aligned'],0)

    def test_silhouette_then_reveal(self):
        left,right=state(41)
        def profile(f):
            return sorted(zip(f['side'][::2],f['side'][1::2]))
        self.assertEqual(profile(left),profile(right))
        self.assertNotEqual(*map(profile,state(26)))
        self.assertEqual([left['normal'],right['normal']],[[0,0,1],[0,1,0]])
        self.assertEqual([score.pose(42,t)['detail'] for t in (29,30)],[0,2])
        for i in (39,40,41,42,43,44,54,55,56):
            self.assertEqual(state(i),[left,right])
        self.assertEqual([round(v*375/1080,2) for v in (70*2,70*6,70*.25)],[48.61,145.83,6.08])
        self.assertEqual(left['tipXY'],[364.5,548])
        self.assertEqual(right['tipXY'],[803,320.5])

    def test_visible_centres_and_depth(self):
        left,right=state(53)
        for field in ('contacts','posts','screenPosts'):
            if field=='screenPosts':
                for j,(a,b) in enumerate(zip(left[field],right[field])):
                    self.assertAlmostEqual(b-a,526 if j%2==0 else 0)
            else:
                self.assertEqual(left[field],right[field])
        self.assertEqual([left['contacts'],left['aligned'],right['aligned']],[4,4,0])
        self.assertEqual(left['screenMarks'],left['screenPosts'])
        self.assertNotEqual(right['screenMarks'],right['screenPosts'])
        for i in (7,21,48,49,53):
            for f in state(i):
                pts=list(zip(f['screenPosts'][::2],f['screenPosts'][1::2]))
                if f['aligned']==0:
                    pts+=list(zip(f['screenMarks'][::2],f['screenMarks'][1::2]))
                self.assertGreater(min(math.dist(a,b) for a,b in itertools.combinations(pts,2)),39)
                self.assertTrue(all(48<x<1032 and 247<y<909 for x,y in pts))

    def test_camera_and_rail_clearance(self):
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for j,f in enumerate(score.expected(r)['vessels']):
                    self.assertEqual(f['volume'],36)
                    points=[score.project(r,j,(x,y,z)) for x in (-1.5,1.5)
                            for z,y in zip(f['side'][::2],f['side'][1::2])]
                    points.append(f['tipXY'])
                    dual=len(r['modes'])==2
                    for x,y in points:
                        self.assertTrue(40<=x<=1040 and 163<y<907,(i,t,x,y))
                        if dual:
                            self.assertTrue(y>256 and (x<527 if j==0 else x>553))
                for lang in ('ko','en'):
                    text=lang,guide.words(r,lang),guide.bays(r,lang)
                    if text in seen:
                        continue
                    seen.add(text)
                    boxes=[]
                    for string,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(string)
                        l,h,u,w=x+a,x+c,y+b,y+d
                        self.assertGreaterEqual(375*font.size/1080,12.8)
                        self.assertTrue(28<=l<h<=1052 and 0<=u<w<=1080)
                        if len(boxes)<3:
                            self.assertTrue(w<150 or u>930)
                        else:
                            self.assertTrue(165<=u<w<234)
                            self.assertTrue(h<535 if len(boxes)==3 else l>545)
                        for p,q,v,z in boxes:
                            self.assertTrue(h<=p or l>=q or w<=v or u>=z)
                        boxes.append((l,h,u,w))

    def test_missing_measurements_and_wrong_orientation(self):
        r=score.pose(53,60)
        rec=dict(pose=r,frame=0,parcels=1,orientation=1,cx=0,cz=0,elevation=90,span=1080,seconds=2,
                 state=score.expected(r),profiles=['0'*64]*2,brightCaps=[0,0],
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('paint','left','right','top','bottom')})
        _,issues=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Coverage','Marker moved','White ring not clear','Gold cap not clear',
                         'Mount colour not clear','Orange band not clear'}<={k[1] for k in issues})
        rec['state']['vessels'][1]['aligned']=4
        with self.assertRaises(AssertionError):
            checks.assess(r,0,rec,model.report())
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flipped',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)

    def test_placeholder_hashes_do_not_pass(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):n for n,r in enumerate(rows)}
        hashlist={f'{j:05}.png':None for j in range(len(rows))}
        flags=[]
        checks.comparisons(ids,[dict(orientation=1,profiles=['x']*len(r['modes'])) for r in rows],hashlist,flags)
        self.assertIn([16,'Expected transition absent'],flags)
        self.assertIn([37,'Missing lift, turn or set-down'],flags)
        self.assertIn(['Control profiles disagree'],flags)

    def test_reject_out_of_scope_poses(self):
        for i,q in ((1,0),(57,30),(7,True),(13,1.),(37,-1),(52,61)):
            with self.assertRaises(ValueError):
                score.pose(i,q)
        for patch in (dict(clock=60),dict(detail=0),dict(modes=[2,1]),dict(scale=75),dict(az=0)):
            with self.assertRaises(ValueError):
                score.expected(dict(score.pose(53,60),**patch))


if __name__=='__main__':
    unittest.main()
