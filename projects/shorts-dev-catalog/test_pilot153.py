"""Local model checks only. No Unity, image creation, capture, acquisition or staging."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks153 as checks
import cover153 as model
import guide153 as guide
import pilot153 as pilot
import score153 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class PaintRig(unittest.TestCase):
    def test_driver_inputs_and_distinct_mobile_questions(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Ink153.shader','Pilot153.cs','Ink153.cs','Scene153.cs'})
        self.assertTrue(settings.endswith(b'/Barrel_1_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertIn('원작',plan['lines'][1]['ko'])
        self.assertIn('모바일',plan['lines'][56]['ko'])
        self.assertEqual(len(plan['docs']),2)
        for lang in ('ko','en'):
            for index in (2,58):
                self.assertTrue(plan['lines'][index-1][lang].endswith('?'))

    def test_all_ticks_and_replays(self):
        rows=score.poses()
        self.assertEqual(len(rows),220)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for a,b,start,stop in score.TRIALS:
            times=[r['clock'] for r in rows if a<=r['id']<=b]
            self.assertEqual(times,sorted(times))
            self.assertEqual(set(times),set(range(start,stop+1)))
        self.assertEqual(score.pose(21,0)['clock'],0)
        self.assertEqual(score.pose(35,0)['clock'],18)
        self.assertEqual(state(29),state(56))
        for i,k in ((2,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(i,k)

    def test_rear_occlusion_is_not_contact(self):
        for row in score.poses():
            if row['view'] not in (4,5,6):
                continue
            back,side=checks.expected(row,score.MODEL)
            self.assertEqual((back['camera'],side['camera']),(score.REAR,score.SIDE))
            self.assertEqual(back['blocked'],row['clock']>=23)
            self.assertEqual(side['blocked'],row['clock'] in (21,22))
            self.assertEqual(back['target'],int(row['clock']==28))
            for k in ('x','z','at','px','pz','target','first','justHit','active'):
                self.assertEqual(back[k],side[k])
        self.assertEqual([p['blocked'] for p in state(17)],[True,False])
        self.assertEqual([p['z'] for p in state(18)],[-.25,-.25])
        self.assertEqual([p['target'] for p in state(20)],[1,1])

    def test_sign_stays_in_place_only_participation_switches(self):
        self.assertEqual([p['active'] for p in state(22)],[False,False])
        self.assertEqual([p['active'] for p in state(23)],[False,True])
        for row in score.poses():
            if not 24<=row['id']<=32:
                continue
            t=row['clock']
            a,b=checks.expected(row,score.MODEL)
            self.assertEqual(a['camera'],b['camera'])
            self.assertEqual([a['target'],b['target']],[int(t>=28),2*int(t>=20)])
            self.assertEqual([a['justHit'],b['justHit']],[t==28,t==20])
            self.assertAlmostEqual(a['z']-b['z'],max(t-20,0)*.05)
        self.assertEqual([p['first'] for p in state(29)],[28,20])
        self.assertEqual([p['pz'] for p in state(30)],[0.,-.4])

    def test_edge_slice_does_not_change_contact(self):
        before,after=state(34),state(35)
        for j in range(2):
            self.assertNotEqual(before[j]['camera'],after[j]['camera'])
            self.assertEqual({k:v for k,v in before[j].items() if k!='camera'},
                             {k:v for k,v in after[j].items() if k!='camera'})
        a,b=state(43)
        self.assertEqual((a['at'],a['first'],a['target']),(20.2,21,2))
        self.assertAlmostEqual(a['z']-a['pz'],-.04)
        self.assertAlmostEqual(a['x']-a['px'],.03)
        self.assertEqual((b['target'],b['z']),(0,-.4))
        self.assertAlmostEqual(b['x']-.05-model.SIGN[0][1],.01)
        self.assertAlmostEqual(model.MESH[0][1]-(b['x']-.05),.02)
        self.assertEqual([p['target'] for p in state(50)],[2,1])
        self.assertEqual(state(49)[0]['z'],a['z'])
        self.assertAlmostEqual(state(49)[1]['z'],-.05)
        self.assertEqual(state(49)[1]['first'],28)

    def test_all_camera_extents_and_handset_distance(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j in (0,1):
                c=score.setup(row,j)[0]
                x,y=score.centre(row,j)
                self.assertTrue(282<x<1038)
                self.assertLess(abs(y-score.BASE[j]),160)
                self.assertAlmostEqual(score.scale(c)*.10*375/1080,
                                       33+1/3 if c==score.SECTION else 5+5/6)
        u,v=score.project(score.REAR,0,0,1.08,0)
        self.assertGreater(score.project(score.REAR,0,1,1.08,0)[0],u)
        self.assertLess(score.project(score.REAR,0,0,2,0)[1],v)
        self.assertGreater(score.project(score.SIDE,0,0,1.08,0)[0],u)
        a,b=score.project(score.SECTION,1,.30,1.10,-.4)
        x,y=score.project(score.SECTION,1,.31,1.10,-.4)
        self.assertAlmostEqual(a,x)
        self.assertAlmostEqual((y-b)*375/1080,10/3)
        self.assertTrue(all(b<735+d+.5<y for d in range(1,8)))
        # First column wholly inside the plate on the side nearest the ball.
        self.assertEqual(math.ceil(a),507)
        self.assertLess(math.ceil(a)+.5-a,1)

    def test_korean_english_type_and_plaques(self):
        for i,k,lang in product(score.VIEWS,range(61),('ko','en')):
            row=score.pose(i,k)
            labels=guide.layout(row,lang)
            self.assertEqual(len(labels),7)
            occupied=[]
            for j,(text,x,y,face,_) in enumerate(labels):
                l,a,r,b=rect(text,x,y,face.size)
                self.assertTrue(28<=l<r<=1052,(i,k,text,l,r))
                self.assertGreaterEqual(face.size*375/1080,13.5)
                lo,hi=(0,150) if j<2 else (930,1080) if j==2 else (150,930)
                self.assertTrue(lo<=a<b<=hi,(text,a,b))
                if j>=3:
                    L,A,R,B=list(guide.plaques(row))[(j-3)//2]
                    self.assertTrue(L<=l and a>=A and R>=r and b<=B,(text,l,a,r,b))
                for L,A,R,B in occupied:
                    self.assertTrue(r<=L or R<=l or a>=B or b<=A,text)
                occupied.append((l,a,r,b))

    def test_reject_changed_state_frozen_images_and_orientation(self):
        r=score.pose(47,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(r,clock=22))
        with self.assertRaises(ValueError):
            checks.expected(r,dict(score.MODEL,hz=50))
        goal=state(47)[0]
        for field,value in [('active',1),('px',.33),('at',math.nan),('first',20),('target',1)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(goal,**{field:value}),goal)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        tests=[dict(orientation=1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,tests,duplicate,problems)
        self.assertEqual(metrics['edgeTicks'],[20.2,28.])
        self.assertEqual(metrics['gapMetres'],.01)
        self.assertEqual(sum(p[-1]=='Repeated flight frame' for p in problems),4)
        self.assertEqual(sum(p[-1]=='Missing change' for p in problems),13)
        tests[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,tests,duplicate,[])

    def test_reject_absent_masks_and_covered_gap(self):
        row=score.pose(47,60)
        trace=dict(orientation=-1,drums=2,pose=row,frame=0,cx=.30,scale=960.,seconds=.35,
                   state=state(47),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,centerTags=[0]*2,gapTags=[8]*7)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertTrue(any('1 cm gap not clear' in p for p in issues))
        self.assertEqual(sum('Centre line' in p for p in issues),2)
        missing={(p[1],p[3]) for p in issues if 'Missing, cropped or covered' in p}
        for j in range(2):
            for part in (0,5,7,8,13,14):
                self.assertIn((j,part),missing)
        self.assertIn((0,9),missing)
        self.assertNotIn((1,9),missing)
        self.assertIn((1,15),missing)
        self.assertNotIn((0,15),missing)


if __name__=='__main__':
    unittest.main()
