"""CPU checks for the proposed bench only. This never stages a scene or encodes a frame."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks150 as checks
import guide150 as guide
import pilot150 as pilot
import raft150 as rig
import score150 as score


def sample(i,t=60):
    return checks.expected(score.pose(i,t),rig.report())


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class DryBench(unittest.TestCase):
    def test_only_pinned_local_inputs_and_two_conditional_questions(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Dock150.shader','Dock150.cs','Pilot150.cs','Scene150.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        for lang in ('ko','en'):
            for index in (2,58):
                self.assertTrue(plan['lines'][index-1][lang].endswith('?'))

    def test_review_and_model_clocks(self):
        rows=score.poses()
        self.assertEqual(len(rows),327)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual([r['view'] for r in rows],sorted(r['view'] for r in rows))
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for trial in score.TRIALS:
            ticks=[r['clock'] for r in rows if r['id'] in dict(trial)]
            self.assertEqual(ticks,sorted(ticks))
            self.assertEqual(set(ticks),set(range(31)))
        for i in (12,21,30,39,48):
            self.assertEqual(score.pose(i-1,60)['clock'],30)
            self.assertEqual(score.pose(i,0)['clock'],0)
        for i,k in ((2,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(i,k)

    def test_contact_is_stationary_and_retracts_before_slide(self):
        for j in (0,1):
            self.assertEqual(sample(5)[j]['tips'],1.)
            self.assertEqual(sample(6)[j]['links'],0)
        self.assertEqual([s['links'] for s in sample(8)],[0,3])
        self.assertEqual([s['tips'] for s in sample(8)],[1.,0.])
        for k in range(61):
            self.assertAlmostEqual(sample(9,k)[0]['tips'],1-k/60)
            self.assertEqual(sample(9,k)[0]['z'],[0,0,0])
        for i in (10,11,25,26):
            for k in range(61):
                for s in sample(i,k):
                    self.assertFalse(s['tips'])
                    self.assertEqual(s['x'],[0,1,2])
                    self.assertEqual(s['y'],[2,2,2])
                    self.assertEqual(s['angle'],[0]*3)
                    self.assertGreater(1-.36-.36,.27)
                    self.assertGreater(.397-.36,.03)
                    self.assertLess(.423,1-.36)

    def test_same_impulse_orthogonal_to_row(self):
        for i in (11,26):
            for j,name in enumerate(('free','joined')):
                s=sample(i)[j]
                self.assertEqual(s['mass'],1+2*j)
                self.assertEqual(s['z'],[v[0]-n for n,v in enumerate(rig.report()[name])])
                self.assertEqual(s['z'][0]*2*s['mass'],3)
        self.assertEqual(sample(26)[0]['z'],[1.5,0.,0.])
        self.assertEqual(sample(26)[1]['z'],[.5]*3)
        for i in (10,11,25,26):
            for k in range(61):
                total=3*score.pose(i,k)['clock']/60
                for s in sample(i,k):
                    self.assertAlmostEqual(sum(s['z']),total,delta=2.e-6)

    def test_rotation_requires_a_second_reading(self):
        for row in score.poses():
            if row['view'] not in (4,5,6):
                continue
            a,b=sample(row['id'],row['tick'])
            self.assertEqual(a['x'],[0,1,2])
            self.assertEqual(a['z'],[0]*3)
            self.assertAlmostEqual(a['distance'],2.)
            self.assertAlmostEqual(b['distance'],2.,delta=2.e-6)
            self.assertEqual(a['angle'][1:],[0.,0.])
            self.assertEqual(b['angle'],[a['angle'][0]]*3)
            self.assertAlmostEqual(a['angle'][0],math.pi*row['clock']/60,places=5)
        end=sample(17)[1]
        self.assertEqual([end['x'],end['z']],[[1.]*3,[-1.,0.,1.]])
        self.assertEqual([score.reading(score.pose(18,60),j) for j in (0,1)],[90,0])
        self.assertGreater(1-2*math.hypot(.36,.27),.099)

    def test_support_height_and_no_floor_impact(self):
        for row in score.poses():
            if row['view']<10:
                continue
            for j in (0,1):
                k=row['clock']
                s=score.state(row,j)
                for n in range(3):
                    y=2 if s['locked']&(1<<n) else 2-4.905*(k/60)**2
                    self.assertAlmostEqual(s['y'][n],y,places=5)
                    gap=y-.15-s['height']
                    if k:
                        self.assertGreater(gap,.14)
                    else:
                        self.assertAlmostEqual(gap,0)
        self.assertEqual([s['y'] for s in sample(34)],[[.77375]*3,[2.]*3])
        self.assertEqual([s['locked'] for s in sample(34)],[0,7])

    def test_cut_and_bypass_are_different_graphs(self):
        for i,links in ((39,[3,3]),(41,[1,3]),(48,[3,3]),(49,[3,7]),(51,[1,5])):
            self.assertEqual([s['links'] for s in sample(i)],links)
            self.assertTrue(all(s['held'] for s in sample(i)))
            self.assertTrue(all(s['y']==[2.]*3 for s in sample(i)))
        for i in (43,53):
            self.assertEqual([s['locked'] for s in sample(i)],[3,7])
            self.assertEqual([s['y'] for s in sample(i)],[[2.,2.,.77375],[2.]*3])
        self.assertEqual(sample(53)[0]['y'],[c[1] for c in rig.report()['cut']])
        self.assertEqual(sample(53)[1]['y'],[c[1] for c in rig.report()['backup']])
        self.assertEqual([sample(i)[1]['focus'] for i in (36,37,38)],[16,3,8])
        self.assertEqual([sample(i)[1]['focus'] for i in (54,55,56)],[16,4,8])

    def test_all_panel_envelopes_and_axis_signs(self):
        for i,k in product(score.VIEWS,range(61)):
            row=score.pose(i,k)
            checks.validate_pose(row)
            scale,cy,cz,up,depth=score.camera(i)
            self.assertAlmostEqual(up**2+depth**2,1.)
            self.assertGreater(scale*.72*375/1080,32.)
            self.assertGreater(scale*.28*375/1080,12.)
            for j in (0,1):
                x,y=score.project(row,j,1,cy,cz)
                self.assertEqual((x,y),(646,345+390*j))
                self.assertGreater(score.project(row,j,2,cy,cz)[0],x)
                self.assertLess(score.project(row,j,1,cy,cz+1)[1],y)
                if i>=30:
                    self.assertLess(score.project(row,j,1,cy+1,cz)[1],y)
                    self.assertGreater(score.project(row,j,1,2.336,.13)[1]-
                                       score.project(row,j,1,1.91,.95)[1],5)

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

    def test_reject_wrong_timing_locked_state_and_duplicate_frames(self):
        row=score.pose(53,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,clock=29))
        with self.assertRaises(ValueError):
            checks.expected(row,{})
        goal=sample(53)[1]
        for field,value in [('held',1),('locked',3),('height',math.nan),('links',1),('mass',2)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(goal,**{field:value}),goal)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        tests=[dict(orientation=1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,tests,duplicate,problems)
        self.assertEqual(metrics['finalLinks'],[1,5])
        self.assertEqual(sum(p[-1]=='Frozen or repeated motion' for p in problems),6)
        self.assertEqual({tuple(p[:-1]) for p in problems if p[-1]=='Missing visual change'},
                         {(4,5),(7,8),(8,9),(29,30),(30,31),(36,37),(37,38),(39,40),
                          (40,41),(47,48),(48,49),(50,51),(54,55),(55,56)})
        tests[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,tests,duplicate,[])

    def test_missing_masks_do_not_pass(self):
        row=score.pose(53,60)
        trace=dict(orientation=-1,crates=6,pose=row,frame=0,cx=1.,scale=154.,seconds=.5,
                   state=sample(53),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48)
        _,problems=checks.assess(row,0,trace,score.MODEL)
        missing={(j,part) for _,j,issue,part,*_ in problems if issue=='Occlusion or area'}
        for j in range(2):
            for part in (*range(10),14,15,16,17,20,21,22):
                self.assertIn((j,part),missing)
            self.assertNotIn((j,10),missing)
        for part in (11,12,13):
            self.assertNotIn((0,part),missing)
            self.assertIn((1,part),missing)


if __name__=='__main__':
    unittest.main()
