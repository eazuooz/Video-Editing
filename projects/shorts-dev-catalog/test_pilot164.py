"""Episode 164. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks164 as checks
import guide164 as guide
import pilot164 as pilot
import pivot164 as model
import score164 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Pivot(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Cart164.shader','Pilot164.cs','Cart164.cs','Scene164.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertTrue(plan['title'].startswith('젤다의 전설 티어스 오브 더 킹덤'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#젤다의전설티어스오브더킹덤'))
        self.assertTrue(all(plan['lines'][1][lang].endswith('?') for lang in ('ko','en')))
        self.assertEqual(len(plan['docs']),2)

    def test_full_sweeps_and_event_samples(self):
        rows=score.poses()
        self.assertEqual(len(rows),648)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        self.assertEqual({r['clock'] for r in rows if 3<=r['view']<=6},set(range(181)))
        self.assertEqual({r['clock'] for r in rows if 11<=r['view']<=16},set(range(241)))
        for i in score.VIEWS:
            a,b=score.CLOCK[i//3-1][i%3:i%3+2]
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            self.assertEqual(set(times),set(range(a,b+1)))
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_waterline_and_first_spill_hold(self):
        a,b=state(11)
        self.assertEqual(a['loss'],0.)
        self.assertAlmostEqual(a['y'][3],a['y'][7])
        self.assertGreater(b['y'][3],b['y'][7])
        self.assertGreater(state(12,4)[0]['loss'],0.)
        self.assertEqual([r['remaining'] for r in state(14)],[1000.,1200.])
        self.assertEqual([r['remaining'] for r in state(20)],[1000.,1200.])
        self.assertEqual([r['remaining'] for r in state(21,0)],[1200.,1200.])
        a,b=state(20)
        self.assertAlmostEqual(a['y'][7],-.03)
        self.assertAlmostEqual(b['y'][7],-.02)
        self.assertGreater((b['y'][7]-a['y'][7])*b['scale']*375/1080,4.)

    def test_two_outer_bolts_and_single_pivot(self):
        # Hinge in isolation follows the same angles as the vessel.
        for j in (0,1):
            for field in ('blueDeg','orangeDeg','angle'):
                self.assertEqual(state(23)[j][field],state(26)[j][field])
            for i in (27,28):
                index=i-27
                d=[math.dist(*[checks.points(state(i,k)[j])[u] for u in (2*index,3+index)])
                   for k in range(61)]
                self.assertEqual(d,sorted(d,reverse=True))
                self.assertAlmostEqual(d[0],.11)
                self.assertEqual(d[-1],0.)
            self.assertEqual(state(29)[j]['x'][:3],[-.275,0.,.275])
            moving=checks.points(state(32)[j])
            for k in (0,2):
                self.assertAlmostEqual(math.dist(moving[k],moving[1]),.275)
                self.assertAlmostEqual(math.dist(moving[k],moving[k+3]),.625)
        self.assertEqual(state(32)[0]['angle'],0.)
        self.assertGreater(state(32)[1]['angle'],11.5)

    def test_reversal_and_true_clearance(self):
        self.assertEqual([r['touching'] for r in state(35)],[3,3])
        for i,k,gap in ((41,1,.09),(47,0,.18)):
            a,b=state(i)
            self.assertEqual(a['touching'],2)
            self.assertEqual(b['touching'],3)
            self.assertAlmostEqual(a['gap'][k],gap)
            self.assertGreater(a['gap'][k]*a['scale']*375/1080,8.8)
            self.assertEqual(b['gap'][k],0.)
            self.assertEqual(a['x'][1],b['x'][1])
        self.assertAlmostEqual(state(41)[1]['angle'],-state(47)[1]['angle'])
        self.assertEqual([r['touching'] for r in state(50)],[3,3])
        # An approaching wheel touches the corner, not the floor below its centre.
        a=state(36,30)[1]
        self.assertLess(a['x'][5],0.)
        self.assertEqual([a['x'][8],a['y'][8]],[0.,.18])

    def test_every_aperture_and_final_crossover(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j,p in enumerate(checks.expected(row,score.MODEL)):
                x,y=score.project(p,j,p['cx'],p['cy'])
                self.assertEqual((x,y),(646,345+390*j))
                self.assertLess(score.project(p,j,p['cx'],p['cy']+.1)[1],y)
                self.assertEqual(p['name'],'hinged' if j or i>=51 else 'rigid')
        a,b=state(56)
        self.assertEqual([a['device'],b['device']],['bowl','cart'])
        self.assertNotEqual(a['scale'],b['scale'])
        for r in (a,b):
            self.assertGreater(r['orangeDeg'],11.)
            self.assertEqual(r['blueDeg'],0.)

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

    def test_wrong_pivot_or_frozen_sequence_is_detected(self):
        row=score.pose(29,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,slide=[60,0]))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(41)[0]
        for field,value in [('x',[0.]),('touching',3),('blueDeg',math.nan),('gap',[0.]*3)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(r,**{field:value}),r)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=-1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        problems=[]
        metrics=checks.comparisons(ids,samples,duplicate,problems)
        self.assertEqual(metrics['spillMl'],[200.,0.])
        self.assertEqual(len(problems),40)
        self.assertTrue(all(p[-1]=='Missing change' for p in problems))
        samples[-1]['orientation']=1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_missing_masks_even_if_numeric_state_matches(self):
        row=score.pose(56,60)
        trace=dict(orientation=1,crates=2,pose=row,frame=0,seconds=1.5,
                   state=state(56),pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,dotTags=[0]*6,dotRgb=[0]*6)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(sum('Wrong axle marker' in p for p in issues),6)
        self.assertEqual(sum('Waterline' in p for p in issues),1)
        self.assertEqual(sum('Missed road contact' in p for p in issues),3)
        missing={(p[1],p[3]) for p in issues if 'Occlusion or area' in p}
        for j in range(2):
            for part in (0,1,2,3,4,5,9,10,12,13,14):
                self.assertIn((j,part),missing)
        self.assertNotIn((0,6),missing)
        self.assertIn((1,6),missing)


if __name__=='__main__':
    unittest.main()
