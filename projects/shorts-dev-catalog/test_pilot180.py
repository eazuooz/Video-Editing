"""Episode 180. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks180 as checks
import guide180 as guide
import pilot180 as pilot
import gloss180 as model
import score180 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Gloss(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Gloss180.shader','Pilot180.cs','Gloss180.cs','Scene180.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(cfg['generatedAudio'])
        self.assertTrue(plan['title'].startswith('사이버펑크 2077'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#사이버펑크2077'))
        self.assertNotIn('gameShots',plan)
        self.assertEqual(cfg['source'],'C59')

    def test_samples_bracket_every_effect(self):
        rows=score.poses()
        self.assertEqual(len(rows),552)
        self.assertEqual(len(score.KEYS),56)
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for i in score.VIEWS:
            a,b=score.CLOCK[i//3-1][i%3:i%3+2]
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times,reverse=a>b))
            sampled=sorted({r['clock'] for r in rows if r['id']==i})
            self.assertEqual((sampled[0],sampled[-1]),(min(a,b),max(a,b)))
            self.assertTrue(all(y-x<=4 for x,y in zip(sampled,sampled[1:])))
            if i%3!=2:
                self.assertEqual(times[-1],score.pose(i+1,0)['clock'])
        self.assertEqual({r['clock'] for r in rows if r['view']==14},set(range(121)))
        self.assertEqual({r['clock'] for r in rows if r['view']==17},set(range(60,121)))
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_scene_agrees_with_score(self):
        text=(pilot.P/'Scene180.cs.txt').read_text('utf8')
        coords=[int(x) for x in text.split('int[] offsets={')[1].split('}')[0].split(',')]
        self.assertEqual(tuple(zip(coords[::2],coords[1::2])),score.OFFSETS)
        self.assertEqual(json.loads('['+text.split('string[] modes={')[1].split('}')[0]+']'),
                         list(model.CASES))
        cases=set()
        for row in score.poses():
            for r in checks.expected(row,score.MODEL):
                cases.add(r['name'])
                targets=list(checks.targets(row,r))
                self.assertEqual(len(targets),12)
                self.assertTrue(all(0<=x<=255 for tag,colors in targets for x in colors))
                if r['name'] in model.MIRROR:
                    self.assertEqual(targets[10][0],5)
                    self.assertEqual(targets[11][1],[234,53,37])
        self.assertEqual(cases,set(model.CASES))

    def test_fixed_surface_and_light_tracking(self):
        for i,t in product(score.VIEWS,range(61)):
            checks.validate_pose(score.pose(i,t))
        self.assertEqual([state(i)[0]['angle'] for i in (15,16,17)],[-60.]*3)
        for i,x in ((15,-.5),(16,0.),(17,.5)):
            r=state(i)[1]
            self.assertAlmostEqual(r['spot'][0],x)
            self.assertAlmostEqual(model.probe(r['name'],r['t'],x,0.)['specular'][0],.8)
        for i,phase in ((18,0),(19,1),(20,2)):
            top,bottom=state(i)
            self.assertEqual(bottom['phase'],phase)
            self.assertEqual(top['spot'],bottom['spot'])
            self.assertEqual(top['light'],bottom['light'])

    def test_width_and_specular_color(self):
        a,b=state(26)
        self.assertEqual((a['metal'],b['metal']),(1,1))
        self.assertEqual([a['rough'],b['rough']],score.MODEL['roughness'])
        self.assertEqual([round(s['width']*100) for s in (a,b)],[17,73])
        self.assertGreater(a['width']*score.RADIUS*375/1080,8)
        self.assertGreater(b['width'],4*a['width'])
        self.assertGreater(a['response'][0],b['response'][0])
        row=score.pose(29,60)
        a,b=state(29)
        self.assertEqual(a['rough'],b['rough'])
        self.assertEqual(a['light'],b['light'])
        self.assertEqual(list(checks.targets(row,a))[-1],(7,[255,255,255]))
        self.assertEqual(list(checks.targets(row,b))[-1],(7,[255,143,67]))
        self.assertNotEqual(score.display(a['response']),score.display(b['response']))

    def test_motion_and_rotation_are_separate(self):
        a,b=state(41)
        self.assertEqual(a['card'],b['card'])
        self.assertEqual(a['image'],b['image'])
        self.assertFalse(a['hit'])
        self.assertTrue(b['hit'])
        samples=[(state(i)[0],state(i)[1]) for i in (42,43,44)]
        self.assertEqual(len({tuple(x['image']) for x,y in samples}),1)
        self.assertTrue(all(x['card']==y['card'] and x['yaw']==y['yaw']==0 for x,y in samples))
        self.assertEqual(samples[1][1]['card'][0],0)
        self.assertTrue(samples[1][1]['hit'])
        phonespan=score.RADIUS*375/1080
        self.assertGreater((samples[-1][1]['image'][0]-state(42,0)[1]['image'][0])*phonespan,45)

    def test_incident_and_reflected_path(self):
        for i,phase in ((45,0),(47,1),(49,2),(50,2)):
            r=state(i)[1]
            self.assertEqual(r['phase'],phase)
            self.assertTrue(r['hit'])
            checks.compare(r['ray'],score.MODEL['bounce'])
            checks.compare(r['target'],score.MODEL['redAt'])
            marks=[score.project(p,735) for p in ((0.,.5,-6.),r['point'],r['target'])]
            for p,q in zip(marks,marks[1:]):
                self.assertGreater(math.dist(p,q)*375/1080,20)
        for i,t,k,hit in ((51,58,89,True),(51,60,90,True),(52,2,91,False)):
            self.assertIn((i,t),score.KEYS)
            r=state(i,t)[1]
            self.assertEqual(r['t'],k)
            self.assertEqual(r['hit'],hit)
            self.assertEqual(list(checks.targets(score.pose(i,t),r))[1][0],5 if hit else 4)
            self.assertEqual(r['point'],state(50)[1]['point'])
            self.assertEqual(r['target'],state(50)[1]['target'])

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

    def test_unusable_capture_is_rejected(self):
        row=score.pose(26,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['trace','trace']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(26)[1]
        with self.assertRaises(AssertionError):
            checks.compare(dict(r,width=math.nan),r)
        trace=dict(frame=0,pose=row,orientation=1,seconds=1.,crates=2,state=state(26),
                   pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,probeTags=[0]*24,probeRgb=[0]*24,
                   sphere=['a'*64,'b'*64])
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertTrue({'Missing surface','Wrong projected area','Wrong half-height bracket',
                         'Optical probe mismatch'}<={p[2] for p in issues})
        self.assertEqual(sum(p[2]=='Optical probe mismatch' for p in issues),24)
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(trace,orientation=0),score.MODEL)

    def test_signature_changes(self):
        # Synthetic conditions in memory, with no frame data or evidence files.
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        traces=[]
        hashes={}
        for i,r in enumerate(rows):
            states=checks.expected(r,score.MODEL)
            balls=[tuple(s['sampled']) if s['name'] in model.MIRROR and r['view']!=13
                   else (s['name'],s['angle'],s['yaw']) for s in states]
            traces.append(dict(pose=r,state=states,orientation=1,sphere=balls,
                               probeTags=[0]*13+[25+states[1]['hit']]))
            hashes[f'{i:05}.png']=str(states)
        issues=[]
        results=checks.comparisons(ids,traces,hashes,issues)
        self.assertEqual(results['redSamples'],61)
        self.assertEqual(issues,[])
        traces[ids[43,60]]['sphere'][0]='drift'
        hashes['%05d.png'%ids[47,60]]=hashes['%05d.png'%ids[46,60]]
        checks.comparisons(ids,traces,hashes,issues)
        self.assertIn(['Fixed reflection changed'],issues)
        self.assertIn([46,47,'Missing movement'],issues)
        traces[ids[43,30]]['probeTags'][13]=25
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,traces,hashes,[])


if __name__=='__main__':
    unittest.main()
