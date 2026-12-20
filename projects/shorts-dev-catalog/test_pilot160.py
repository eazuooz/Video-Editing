"""Episode 160. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks160 as checks
import guide160 as guide
import pilot160 as pilot
import line160 as model
import score160 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Camp(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Camp160.shader','Pilot160.cs','Camp160.cs','Scene160.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertTrue(plan['title'].startswith('더 라스트 오브 어스 2'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#더라스트오브어스파트2'))
        for lang in ('ko','en'):
            for i in (2,58):
                self.assertTrue(plan['lines'][i-1][lang].endswith('?'))

    def test_times_and_review_holds(self):
        rows=score.poses()
        self.assertEqual(len(rows),564)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for i in score.VIEWS:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            physical={r['clock'] for r in rows if r['id']==i}
            self.assertEqual(times,sorted(times))
            self.assertEqual(physical,set(range(times[0],times[-1]+1)))
        self.assertEqual({r['lit'] for r in rows if r['id']==8},set(range(14)))
        self.assertEqual({r['lit'] for r in rows if r['id']==9},set(range(13)))
        self.assertEqual({r['clock'] for r in rows if r['view']>=17},set(range(181)))
        for i,k in ((2,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(i,k)

    def test_control_cases_and_lengths(self):
        self.assertEqual(state(5),state(20))
        self.assertGreater(state(5)[0]['penetration'],.31)
        self.assertLess(state(5)[1]['penetration'],1e-6)
        self.assertAlmostEqual(state(14)[0]['length'],3.49787594)
        self.assertAlmostEqual(state(23)[1]['length'],3.87288627)
        for i in (16,17):
            j=i-16
            for k in range(61):
                p=state(i,k)[j]
                self.assertAlmostEqual(sum(p['x']),0.)
                self.assertAlmostEqual(p['length'],(.4,.1)[j]+(-.15,.15)[j]*k/60)
        self.assertEqual([p['length'] for p in state(17)],[.25,.25])

    def test_two_point_example_steps_not_clock_ticks(self):
        for i,stage in ((27,0),(28,1),(30,2),(33,3),(34,4)):
            b=state(i)[1]
            self.assertEqual(score.pose(i,60)['clock'],0)
            for field in ('length','penetration','maxError'):
                self.assertAlmostEqual(b[field],model.corner(stage)[field])
            self.assertEqual(b['x'][0],model.corner(0)['points'][0][0])
        self.assertEqual(state(28)[1],state(30)[0])
        self.assertEqual(state(30)[1],state(33)[0])
        self.assertGreater(state(34)[1]['penetration']*score.camera(11)[2],5.)
        self.assertLess(state(34)[1]['penetration'],.006)

    def test_real_seventh_span_and_nearest_not_assumed_midpoint(self):
        a,b=state(47)
        self.assertEqual(a['knotPenetration'],0.)
        self.assertGreater(a['penetration']*score.camera(15)[2]*375/1080,10.)
        self.assertLess(b['penetration'],1.e-6)
        self.assertNotAlmostEqual(b['nearX'],sum(b['x'])/2,3)
        for j in range(2):
            for axis in ('x','y'):
                self.assertEqual(state(47)[j][axis],state(44)[j][axis][6:8])
        self.assertEqual(state(47),state(50))

    def test_focus_is_the_actual_worst_span(self):
        for j,p in enumerate(state(41)):
            self.assertEqual(score.pose(39,60)['clock'],60)
            distances=[math.hypot(x2-x1,y2-y1) for x1,y1,x2,y2 in
                       zip(p['x'],p['y'],p['x'][1:],p['y'][1:])]
            self.assertEqual(abs(distances[p['focus']]-.25),max(abs(d-.25) for d in distances))
            self.assertAlmostEqual(p['maxError'],(.0518857523,.0016585053)[j])
            self.assertEqual(state(56)[j]['x'][0],0.)
            self.assertNotEqual(state(56)[j]['x'][-1],state(55)[j]['x'][-1])

    def test_every_pose_in_aperture_and_rail_clipping(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            cx,cy,s=score.camera(row['view'])
            x,y=score.project(row,0,cx,cy)
            self.assertEqual((x,y),(646,345))
            self.assertLess(score.project(row,0,cx,cy+.1)[1],345)
            if row['view'] in (8,9,10,11,15,16):
                a,b=score.project(row,0,*model.RAIL)
                self.assertGreater(a-math.sqrt((s*model.BAR)**2-(b-345-187)**2),283)
                self.assertGreater(b+s*model.BAR,345+187)
                self.assertLess(b-s*model.BAR,345+145)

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

    def test_changed_input_and_frozen_sequence_rejected(self):
        row=score.pose(49,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['one','alternate']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        span=state(49)[0]
        for field,value in [('x',[1.3]),('penetration',0.),('nearY',math.nan),('focus',0)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(span,**{field:value}),span)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,samples,duplicate,problems)
        self.assertEqual(metrics['coveredMotion'],[0,180])
        self.assertEqual(len(problems),27)
        self.assertTrue(all(p[-1]=='Missing change' for p in problems))
        samples[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_missing_masks_fail_even_if_solver_matches(self):
        row=score.pose(47,60)
        cx,cy,s=score.camera(row['view'])
        trace=dict(orientation=-1,crates=2,pose=row,frame=0,cx=cx,cy=cy,scale=s,seconds=.4,
                   state=state(47),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,dotTags=[0]*26,dotRgb=[0]*26)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(sum('Missing or miscoloured knot' in p for p in issues),4)
        self.assertEqual(sum('Overlap not visible' in p for p in issues),1)
        self.assertEqual(sum('Nearest point not marked' in p for p in issues),2)
        missing={(p[1],p[3]) for p in issues if 'Occlusion or area' in p}
        for j in range(2):
            for part in (0,1,2,14,18,21):
                self.assertIn((j,part),missing)
            self.assertNotIn((j,3),missing)


if __name__=='__main__':
    unittest.main()
