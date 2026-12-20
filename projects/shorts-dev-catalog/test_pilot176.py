"""Episode 176. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks176 as checks
import guide176 as guide
import pilot176 as pilot
import shard176 as model
import score176 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Shard(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Shard176.shader','Pilot176.cs','Shard176.cs','Scene176.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(cfg['generatedAudio'])
        self.assertTrue(plan['title'].startswith('로스트아크 카멘'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#로스트아크'))
        self.assertNotIn('gameShots',plan)
        self.assertEqual(cfg['source'],'C55')

    def test_samples_bracket_every_effect(self):
        rows=score.poses()
        self.assertEqual(len(rows),438)
        self.assertEqual(len(score.KEYS),54)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for i in score.VIEWS:
            a,b=score.CLOCK[i//3-1][i%3:i%3+2]
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            self.assertEqual({r['clock'] for r in rows if r['id']==i},set(range(a,b+1)))
            if i%3!=2:
                self.assertEqual(times[-1],score.pose(i+1,0)['clock'])
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_immutable_hull_and_cameras(self):
        geometry=model.geometry()
        for i,t in product(score.VIEWS,range(61)):
            checks.validate_pose(score.pose(i,t))
        for cam in model.VIEWS:
            roof=model.project(model.MARKS['apex'],cam)
            door=model.project(model.MARKS['door'],cam)
            self.assertLess(roof[1],model.CENTER[1])
            self.assertLess(model.CENTER[1],door[1])
            self.assertGreater(min(roof[1],360-door[1])*375/1080,8)
        self.assertEqual(state(8)[1],state(32)[0])
        self.assertEqual(state(29)[1],state(32)[1])
        self.assertEqual(geometry,model.geometry())
        self.assertEqual(geometry['vertices'][-1],list(model.MARKS['apex']))

    def test_scene_agrees_with_score(self):
        text=(pilot.P/'Scene176.cs.txt').read_text('utf8')
        def array(label):
            return [int(v) for v in text.split('int[] '+label+'={',1)[1].split('}',1)[0].strip().split(',')]
        self.assertEqual(array('faces'),sum(model.geometry()['triangles'],[]))
        coords=array('coords')
        self.assertEqual(len(coords),len(score.POINTS)*2)
        self.assertEqual(tuple(zip(coords[::2],coords[1::2])),
                         tuple((int(x),int(y)) for x,y in score.POINTS))

    def test_marks_in_frame_and_wide_enough(self):
        self.assertEqual(score.PIXELS[0][0],score.PIXELS[1][0])
        self.assertGreater((score.PIXELS[2][0]-score.PIXELS[3][0])*375/1080,16)
        for n,sign in enumerate((1,-1)):
            x,y,_=model.project((0.,5+sign*38/36,-.06))
            self.assertLess(math.dist((x,y),score.PIXELS[n]),.6)
            for cam in model.VIEWS:
                left=model.project((-.117,5+sign*38/36,-.06),cam)[0]
                right=model.project((.117,5+sign*38/36,-.06),cam)[0]
                self.assertGreater((right-left)*375/1080,2)
        for i in (17,20,23,26):
            row=score.pose(i,60)
            for n in (0,1):
                shifted=(n==1 or i>=20)
                at=score.POINTS[n+2 if shifted else n]
                p=score.probe(row,1,*at)
                checks.compare(p['read'],list(score.POINTS[n]))
                self.assertEqual(p['ink'],0)
                self.assertEqual(p['blur'],0)

    def test_raw_lens_and_blur_do_not_leak_into_cut(self):
        for i,t in product(range(12,36),range(0,61,2)):
            row=score.pose(i,t)
            fx=score.state(row,1)['fx']
            self.assertEqual([fx[1],fx[6]],[0.,0.])
            for x,y in score.POINTS[::3]:
                p=score.probe(row,1,x,y)
                self.assertEqual(p['blur'],0)
                self.assertEqual(len(model.taps(p)),1)
                u,v=x,y
                for k,(_,_,_,_,a,b) in enumerate(model.CUTS):
                    plus=p['distances'][k]>=0
                    amount=fx[2 if plus else 3] if k==0 else fx[5]
                    u+=a*(amount if plus else -amount)
                    v+=b*(amount if plus else -amount)
                checks.compare(p['raw'],[float(u),float(v)])
        self.assertEqual(state(29)[1]['parts'][9:16],[0,1,2,3,4,5,7])
        self.assertEqual(state(23)[1]['samples'][22],0)
        self.assertEqual(state(26)[1]['samples'][22],1)

    def test_blur_uses_radius_not_depth(self):
        x,y,d=model.project(model.MARKS['door'])
        self.assertEqual(d,model.project(model.MARKS['clock'])[2])
        r=score.pose(50,60)
        self.assertEqual(score.probe(r,1,x,y)['blur'],12)
        self.assertEqual(score.probe(r,1,*model.CENTER)['blur'],0)
        self.assertEqual(state(50)[1]['samples'][71::4],[0,6,12])
        self.assertEqual(state(41)[1]['samples'][64:66],[419.04,144.])
        self.assertEqual(score.probe(score.pose(44,60),1,504.,144.)['read'],[504.,144.])
        for i in (35,56):
            upper,lower=state(i)
            for field in ('fx','samples','parts','projected','viewName'):
                self.assertEqual(upper[field],lower[field])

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

    def test_corrupt_trace_is_rejected(self):
        row=score.pose(26,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['clean','all']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(26)[1]
        with self.assertRaises(AssertionError):
            checks.compare(dict(r,samples=[math.nan]*80),r)
        counts=[720*360]+[0]*7
        trace=dict(frame=0,pose=row,orientation=1,invert=0,seconds=84/60,crates=1,corners=90,
                   state=state(26),frontCounts=counts,sideCounts=counts,
                   pixels=[1080**2-2*720*360,720*360,720*360],
                   rgb=[0x550061]*32,predicted=[0]*32,front='f'*64,side='a'*64,panel=['b'*64]*2)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        problems={p[2] for p in issues}
        self.assertTrue({'Source identity','Obscured surface','Missing dark seam',
                         'Displaced white ticks missing','Color remains in monochrome',
                         'Shader disagrees with linear source samples'}<=problems)
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(trace,orientation=0),score.MODEL)
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(trace,pixels=[1080**2,0,0]),score.MODEL)

    def test_frozen_sequences_and_mismatched_restore(self):
        # Synthetic repeated signatures never leave the test. No evidence files.
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        traces=[]
        hashes={}
        for i,r in enumerate(rows):
            states=checks.expected(r,score.MODEL)
            panels=[s['viewName'] if not any(s['fx']) else 'frozen' for s in states]
            traces.append(dict(pose=r,state=states,orientation=1,invert=0,
                               front='front',side='side',frontCounts=[],sideCounts=[],
                               corners=123,panel=panels))
            hashes[f'{i:05}.png']='frozen'
        issues=[]
        result=checks.comparisons(ids,traces,hashes,issues)
        self.assertEqual(result['horizontalGap'],48)
        self.assertEqual(result['recovered'],[35,56])
        self.assertIn('Insufficient distinct motion samples',{p[1] for p in issues})
        self.assertIn('Missing transition',{p[2] for p in issues})
        # A unique signature for each analytical combination should satisfy
        # both the revisit and the motion constraints.
        for i,record in enumerate(traces):
            record['panel']=[s['viewName'] if not any(s['fx']) else tuple(s['fx'])
                             for s in record['state']]
            hashes[f'{i:05}.png']=tuple(record['panel'])
        issues=[]
        checks.comparisons(ids,traces,hashes,issues)
        self.assertEqual(issues,[])
        traces[-1]['panel'][1]='different'
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,traces,hashes,[])


if __name__=='__main__':
    unittest.main()
