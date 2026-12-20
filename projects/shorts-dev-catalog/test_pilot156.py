"""Episode 156. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks156 as checks
import guide156 as guide
import pilot156 as pilot
import rope156 as model
import score156 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Tether(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Lift156.shader','Pilot156.cs','Lift156.cs','Scene156.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertTrue(plan['title'].startswith('산나비') and plan['title'].endswith('#산나비'))
        self.assertEqual(len(plan['docs']),3)
        self.assertIn('오백 개 이상',plan['lines'][52]['ko'])
        for lang in ('ko','en'):
            for index in (2,58):
                self.assertTrue(plan['lines'][index-1][lang].endswith('?'))

    def test_times_and_review_holds(self):
        rows=score.poses()
        self.assertEqual(len(rows),364)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        self.assertEqual({s for pair in score.TRIALS.values() for s in pair},set(model.CASES))
        for i in score.VIEWS:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            a,b=score.CLOCK[i]
            self.assertEqual(times,sorted(times))
            self.assertEqual(set(times),set(range(a,b+1)))
            if i in score.MOVE:
                self.assertEqual(set(times[score.MOVE[i]:]),{b})
        self.assertEqual([p['justCrossed'] for p in state(41,26)],[False,True])
        self.assertEqual(state(41,26),state(41))
        for i,k in ((2,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(i,k)

    def test_initial_angle_positions_and_direction(self):
        a,b=state(6)
        self.assertAlmostEqual(a['x'],b['x'])
        self.assertAlmostEqual(a['y'],b['y'])
        self.assertNotEqual(a['pinX'],b['pinX'])
        a,b=state(8)
        self.assertGreater(a['dx'],0)
        self.assertLess(b['dx'],0)
        a,b=state(23)
        self.assertNotEqual((a['x'],a['y']),(b['x'],b['y']))
        self.assertAlmostEqual(a['x']/a['length'],b['x']/b['length'])
        a,b=state(25)
        self.assertTrue(a['x']<0<b['x'])
        self.assertLess(state(26)[0]['x'],0)

    def test_release_velocity_is_not_an_extra_kick(self):
        for i,j,sx,sy in ((12,0,1,-1),(15,1,1,1),(20,1,-1,-1)):
            r=state(i)[j]
            self.assertTrue(r['justReleased'] and r['arrow'])
            self.assertGreater(sx*r['dx'],0)
            self.assertGreater(sy*r['dy'],0)
            self.assertFalse(r['attached'])
            self.assertEqual(r['tension'],0)
            self.assertAlmostEqual((r['x']-r['pinX'])*r['vx']+(r['y']-model.H)*r['vy'],0.)
        self.assertEqual(state(55),state(12))
        self.assertTrue(state(17)[1]['crossed'])
        self.assertTrue(state(19)[1]['arrow'])
        turn={r['clock']:score.state(r,1) for r in score.poses() if r['id']==20}
        self.assertTrue(turn[110]['vx']>0>turn[111]['vx'])
        self.assertFalse(turn[110]['arrow'] or turn[111]['arrow'])
        self.assertLess(state(20)[1]['vx'],0)
        self.assertEqual([p['crossed'] for p in state(56)],[True,False])

    def test_manual_and_aided_use_same_origin_and_drop(self):
        row=score.pose(38,60)
        dots=[score.project(row,1,c['x'],1.65,-.47)[0] for c in model.options()]
        self.assertTrue(all(282<x-15<x+15<1038 for x in dots))
        self.assertTrue(all(right-left>26 for left,right in zip(dots,dots[1:])))
        for i in (33,36,38):
            a,b=state(i)
            for field in ('x','y','vx','vy','pinX','length','drop'):
                self.assertEqual(a[field],b[field])
            self.assertTrue(a['goal'] and b['goal'])
        launch=next(r for r in score.poses() if r['id']==40 and r['clock']==66)
        a,b=checks.expected(launch,score.MODEL)
        self.assertTrue(a['justReleased'] and b['justReleased'])
        self.assertEqual([a['length'],b['length']],[3.,2.5])
        self.assertEqual([p['vx'] for p in state(41)],[a['vx'],b['vx']])
        self.assertEqual([round(p['x'],3) for p in state(41)],[3.807,5.068])
        self.assertEqual([abs(p['x']-model.TARGET)<=model.TOL for p in state(41)],[False,True])
        self.assertIn('구간 안',[item[0] for item in guide.local(score.pose(41,60),'ko')])

    def test_reeling_and_moving_anchor_are_not_interchangeable(self):
        for i in range(42,48):
            for t in range(61):
                a,b=state(i,t)
                self.assertAlmostEqual(a['pinX'],0.)
                self.assertAlmostEqual(b['length'],3.)
                self.assertAlmostEqual(3.-a['length'],b['pinX'])
        self.assertEqual(state(47)[0]['length'],2.25)
        self.assertEqual(state(47)[1]['pinX'],.75)
        plain,moving=state(49)
        self.assertEqual(plain['drop'],moving['drop'])
        self.assertEqual(moving['lengthRate'],-1.40625)
        self.assertTrue(plain['dy']<moving['dy']<0)
        radial=moving['vx']*moving['x']+moving['vy']*(moving['y']-model.H)
        self.assertAlmostEqual(radial/moving['length'],moving['lengthRate'])

    def test_every_projected_pose_and_actual_direction(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j,r in enumerate(checks.expected(row,score.MODEL)):
                x,y=checks.marker(row,j,r)
                self.assertTrue(282<x<1038)
                self.assertLess(abs(y-score.BASE[j]),151)
                if r['arrow']:
                    u,v=list(checks.direction(row,j,r))[-1]
                    self.assertAlmostEqual((u-x)/70/1.56,r['dx'])
                    self.assertAlmostEqual((y-v)/70/1.56/.99,r['dy'])
                if r['goal']:
                    a=score.project(row,j,4.85,0)[0]
                    b=score.project(row,j,5.15,0)[0]
                    self.assertGreater((b-a)*375/1080,7)
                if r['attached']:
                    self.assertGreater(r['tension'],0)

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

    def test_changed_input_and_frozen_video_are_rejected(self):
        r=score.pose(49,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(r,trials=['manual','auto']))
        with self.assertRaises(ValueError):
            checks.expected(r,dict(score.MODEL,hz=50))
        goal=state(49)[1]
        for field,value in [('attached',0),('lengthRate',0.),('vy',math.nan),('drop',38),('pinX',.1)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(goal,**{field:value}),goal)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,samples,duplicate,problems)
        self.assertEqual(metrics['windAndRail'],[2.25,3.])
        self.assertEqual(len(problems),26)
        self.assertTrue(all(p[-1]=='Missing change' for p in problems))
        samples[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_covered_cargo_and_missing_status_light(self):
        row=score.pose(41,60)
        trace=dict(orientation=-1,crates=2,pose=row,frame=0,cx=1.3,scale=70.,seconds=122/60,
                   state=state(41),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,centerTags=[0]*2,pinTags=[0]*2,centerRgb=[0]*2)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(sum('Missing centre or pin' in p for p in issues),2)
        self.assertEqual(sum('Wrong centre light' in p for p in issues),2)
        missing={(p[1],p[3]) for p in issues if 'Occlusion or area' in p}
        for j in range(2):
            for part in (0,1,2,4,5,7,8,9):
                self.assertIn((j,part),missing)
            self.assertNotIn((j,3),missing)
            self.assertNotIn((j,6),missing)


if __name__=='__main__':
    unittest.main()
