"""Episode 172. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks172 as checks
import guide172 as guide
import pilot172 as pilot
import drum172 as model
import score172 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Drum(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Drum172.shader','Pilot172.cs','Drum172.cs','Scene172.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(cfg['generatedAudio'])
        self.assertEqual(cfg['soundPlan']['miss'],{'whoosh':18})
        self.assertEqual(cfg['soundPlan']['full'],{'whoosh':18,'drum':24})
        self.assertEqual(cfg['soundPlan']['late'],{'whoosh':18,'drum':30})
        self.assertTrue(plan['title'].startswith('스트리트 파이터 6'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#스트리트파이터6'))
        self.assertNotIn('gameShots',plan)

    def test_samples_bracket_every_effect(self):
        rows=score.poses()
        self.assertEqual(len(rows),448)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        self.assertEqual({r['clock'] for r in rows if r['view']==18},set(range(61)))
        self.assertEqual({name for r in rows for name in r['trials']},set(model.CASES))
        for i in score.VIEWS:
            a,b=score.CLOCK[i//3-1][i%3:i%3+2]
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            self.assertEqual({r['clock'] for r in rows if r['id']==i},set(range(a,b+1)))
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_arms_cameras_and_clear_apertures(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j in (0,1):
                r=score.state(row,j)
                base=score.BASE[j]
                center=score.project(row,j,r,(score.lens(row['view'])[2],.94,0.))
                self.assertLessEqual(abs(center[1]-base),2.)
                self.assertLess(score.project(row,j,r,(0.,1.1,0.))[1],center[1])
                self.assertAlmostEqual(math.dist(r['grip'],r['bulb']),model.ARM*.74)
                self.assertEqual(r['shoulder'][2],r['bulb'][2])
        with self.assertRaises(ValueError):
            score.arm([10.,0.,0.],[11.,0.,0.])

    def test_touch_hold_and_local_rebound(self):
        a,b=state(8)
        self.assertEqual(a['bulb'],b['bulb'])
        self.assertEqual(a['origin'],b['origin'])
        self.assertEqual(a['gap'],0.)
        for i in (13,14,15,16):
            self.assertTrue(state(i)[1]['held'])
        self.assertFalse(state(17)[1]['held'])
        self.assertGreater(state(17)[1]['gap'],0.)
        self.assertNotEqual(state(13)[1]['clockDeg'],state(16)[1]['clockDeg'])
        self.assertEqual(state(13)[1]['elbow'],state(16)[1]['elbow'])
        self.assertAlmostEqual(state(20)[1]['center'][0]-state(20)[0]['center'][0],.1)
        self.assertEqual(state(23)[1]['center'],state(23)[0]['center'])

    def test_camera_moves_world_not_the_clock(self):
        r=score.pose(24,60)
        self.assertEqual(r['clock'],24)
        a,b=state(24)
        self.assertEqual(a['center'],b['center'])
        pa,pb=[checks.probes(r,j,s) for j,s in enumerate((a,b))]
        for k in (0,1,2,4):
            self.assertAlmostEqual(pa[k][0]-pb[k][0],.03*.8*score.SCALE)
            self.assertAlmostEqual(pa[k][1]-pb[k][1]+390,.009*score.SCALE)
        self.assertEqual(pa[3][0],pb[3][0])
        self.assertAlmostEqual(pb[3][1]-pa[3][1],390)
        self.assertEqual(state(26)[1]['cameraOffset'],[0.,0.,0.])

    def test_meter_and_burst_do_not_use_held_time(self):
        self.assertEqual([p['remaining'] for p in state(31)],[70,70])
        self.assertEqual([p['trail'] for p in state(31)],[70.,100.])
        self.assertEqual([p['trail'] for p in state(34)],[70.,85.])
        self.assertEqual([p['trail'] for p in state(35)],[70.,70.])
        a,b=state(37)
        self.assertTrue(a['held'] and b['held'])
        self.assertEqual(a['particles'],[])
        self.assertEqual(len(b['particles']),24)
        self.assertNotEqual(b['particles'][:3],b['origin'])

    def test_no_contact_and_mistimed_cue(self):
        a,b=state(43)
        self.assertGreater(a['gap'],.10)
        self.assertEqual(a['events'],[])
        self.assertIn('drum',b['events'])
        self.assertEqual([a['remaining'],b['remaining']],[100,70])
        for i,k in product(range(45,51),range(61)):
            a,b=state(i,k)
            for key in ('events','name'):
                a.pop(key)
                b.pop(key)
            self.assertEqual(a,b)
        self.assertEqual(state(50)[0]['events'],['drum'])
        self.assertAlmostEqual(state(50)[0]['gap'],.1751500941)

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

    def test_changed_timing_and_frozen_clock_rejected(self):
        row=score.pose(29,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['bare','full']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(41)[0]
        for field,value in [('events',[]),('local',3),('gap',math.nan),('held',1)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(r,**{field:value}),r)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=-1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,samples,duplicate,problems)
        self.assertEqual(metrics['extraHold'],[25,26,27,28])
        self.assertEqual(len(problems),60)
        samples[-1]['orientation']=1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_missing_drum_markers_and_cue_graph(self):
        row=score.pose(43,60)
        trace=dict(orientation=1,crates=2,pose=row,frame=0,seconds=24/60,
                   state=state(43),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,probeTags=[0]*10,probeRgb=[0]*10)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(sum('Marker missing or obscured' in p for p in issues),10)
        missing={(p[1],p[3]) for p in issues if 'Occlusion or area' in p}
        for j in range(2):
            for part in (0,1,3,4,5,6,7,8,9,10,11,14,16,17,18,20,21):
                self.assertIn((j,part),missing)
        self.assertNotIn((0,2),missing)
        self.assertNotIn((0,19),missing)
        self.assertIn((1,2),missing)
        self.assertIn((1,19),missing)


if __name__=='__main__':
    unittest.main()
