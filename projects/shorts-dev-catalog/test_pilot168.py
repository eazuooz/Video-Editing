"""Episode 168. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks168 as checks
import guide168 as guide
import pilot168 as pilot
import wire168 as model
import score168 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Wire(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Wire168.shader','Pilot168.cs','Wire168.cs','Scene168.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertTrue(plan['title'].startswith('포르자 호라이즌 6'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#포르자호라이즌6'))
        self.assertTrue(all(plan['lines'][1][lang].endswith('?') for lang in ('ko','en')))
        self.assertNotIn('gameShots',plan)

    def test_display_sweeps_and_holds(self):
        rows=score.poses()
        self.assertEqual(len(rows),350)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        self.assertEqual({r['clock'] for r in rows if r['view']==12},set(range(33)))
        self.assertEqual({r['clock'] for r in rows if 13<=r['view']<=15},set(range(49)))
        self.assertEqual({r['scene'] for r in rows},set(model.SCENES))
        for i in score.VIEWS:
            a,b=score.CLOCK[i//3-1][i%3:i%3+2]
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            self.assertEqual({r['clock'] for r in rows if r['id']==i},set(range(a,b+1)))
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_geometry_at_every_cue_progress_and_panel(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j in (0,1):
                r=score.state(row,j)
                x,y=score.cable(r,j,0)
                u,v=score.cable(r,j,1)
                self.assertGreater(u,x)
                self.assertAlmostEqual((v-y)/(u-x),r['slope'])
                self.assertGreaterEqual(r['width']*score.CELL*375/1080,4.8)
                for ax,ay,hit in score.sample_points(row,j):
                    lineY=y+(ax-x)*r['slope']
                    self.assertEqual(int(-35<=ay-lineY<35),hit)
        self.assertEqual(score.cell_center(0,0),(698.,219.))
        self.assertEqual(score.cell_center(1,119),(1006.,861.))

    def test_hits_and_counterexample(self):
        self.assertEqual([r['values'][29] for r in state(11)],[1.,.5])
        self.assertEqual([r['values'][29] for r in state(14)],[0.,.25])
        s=score.pose(33,60)
        self.assertEqual(s['clock'],6)
        self.assertEqual(score.state(s,1)['values'][29],.5)
        self.assertEqual(model.probe('wire',6,5,2)['exact'],.375)
        row=score.pose(35,60)
        self.assertEqual(row['clock'],8)
        self.assertFalse(any(hit for x,y,hit in score.sample_points(row,0)))
        hits=[h for x,y,h in score.sample_points(row,1)]
        self.assertEqual([sum(hits[k:k+4]) for k in range(0,16,4)],[1]*4)
        self.assertEqual([r['missed'] for r in state(38)],[16,0])

    def test_blur_history_and_reset_are_separate(self):
        a,b=state(27)
        self.assertEqual((max(a['values']),max(b['values'])),(1.,.75))
        self.assertFalse(any(any(r['values']) for r in state(29)))
        a,b=state(44)
        self.assertEqual(a['values'][48],0.)
        self.assertAlmostEqual(b['values'][48],.72624274)
        a,b=state(46)
        self.assertAlmostEqual(a['values'][48],.72624274)
        self.assertEqual(b['values'][48],0.)
        self.assertAlmostEqual(state(47)[0]['values'][48],.0969417)

    def test_missing_columns_and_measurement_reference(self):
        for i in (48,49,50):
            a,b=state(i)
            self.assertEqual(a['values'].count(-1.),60)
            self.assertNotIn(-1.,b['values'])
            self.assertEqual(b['mistakes'],0)
        self.assertEqual([r['mistakes'] for r in state(51)],[6,0])
        self.assertEqual([r['mistakes'] for r in state(53)],[6,18])
        for r in state(53):
            one=model.frame('bar',41)['one']
            missed=sum(v!=one[n//12][n%12] for n,v in enumerate(r['values']))
            self.assertEqual(missed,r['mistakes'])

    def test_palette_and_explanatory_labels(self):
        self.assertEqual(score.ink(0.),0xf3efd8)
        self.assertEqual(score.ink(1.),0x0e2038)
        self.assertEqual(score.ink(-1.),0x526f88)
        self.assertEqual(len({score.ink(i/8) for i in range(9)}),9)
        for v in (math.nan,-.1,1.1):
            with self.assertRaises(ValueError):
                score.ink(v)
        for i,name in ((24,'FXAA'),(30,'MSAA'),(39,'TAA')):
            self.assertIn(name,guide.clockline(score.pose(i,60),'en'))
        self.assertIn('37.5%',guide.titles(score.pose(33,60))[1])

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

    def test_wrong_detector_or_frozen_sequence_is_detected(self):
        row=score.pose(29,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['post','one']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(41)[0]
        for field,value in [('values',[0.]),('missed',3),('origin',math.nan),('taps',4)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(r,**{field:value}),r)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=-1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,samples,duplicate,problems)
        self.assertEqual(metrics['blank'],[16,0])
        self.assertEqual(len(problems),39)
        self.assertTrue(all(p[-1]=='Missing change' for p in problems))
        samples[-1]['orientation']=1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_missing_masks_even_if_numeric_state_matches(self):
        row=score.pose(35,60)
        trace=dict(orientation=1,crates=2,pose=row,frame=0,seconds=8/60,
                   state=state(35),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,cellTags=[0]*240,cellRgb=[0]*240,
                   sampleTags=[0]*32,sampleRgb=[0]*32)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(sum('Missing sample or wrong colour' in p for p in issues),20)
        self.assertEqual(sum('Projected strip' in p for p in issues),2)
        self.assertEqual(sum('Grid centre' in p for p in issues),240)
        missing={(p[1],p[3]) for p in issues if 'Occlusion or area' in p}
        for j in range(2):
            for part in (0,1,2,3,5,6,7,8,9,10,11):
                self.assertIn((j,part),missing)
        self.assertNotIn((0,4),missing)
        self.assertIn((1,4),missing)


if __name__=='__main__':
    unittest.main()
