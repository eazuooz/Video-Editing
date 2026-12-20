"""Episode 189. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks189 as checks
import guide189 as guide
import pilot189 as pilot
import pulse189 as model
import score189 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Pulse(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Pulse189.shader','Pilot189.cs','Pulse189.cs','Scene189.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(cfg['generatedAudio'])
        self.assertTrue(plan['title'].startswith('블러드본'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#블러드본'))
        self.assertNotIn('gameShots',plan)
        self.assertEqual(cfg['source'],'A23')

        self.assertEqual(cfg['extraTrial'],dict(cap=1,lowerOnly=[9],both=[10,11,12],modelGain=2))

    def test_track_coverage(self):
        rows=score.poses()
        self.assertEqual(len(rows),632)
        self.assertEqual(len(score.KEYS),62)
        self.assertEqual(len(rows),len({(r['id'],r['tick']) for r in rows}))
        for i in score.VIEWS:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            samples=[r['clock'] for r in rows if r['id']==i]
            self.assertEqual((samples[0],samples[-1]),(times[0],times[-1]))
            self.assertTrue(all(b-a<=3 for a,b in zip(samples,samples[1:])))
            if i%3!=2:
                self.assertEqual(times[-1],score.pose(i+1,0)['clock'])
        counts={(r['view'],r['clock']) for r in rows}
        for v,ticks in ((7,[58,59,60,61]),(11,[59,60,61]),(13,[44,45]),(14,[60,104,105]),
                        (15,[79,80]),(16,[80,81,119,120])):
            self.assertTrue({(v,t) for t in ticks}<=counts)
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_source_agreement_and_separate_award_limit(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            for j,r in enumerate(state(i,t)):
                raw=model.frame(r['route'],r['rule'],row['clock'],r['pressure'])
                self.assertEqual(r['rawHp'],5 if i==3 else raw['hp'])
                self.assertEqual(r['rawGain'],raw['healed'])
                self.assertEqual(r['off'],raw['off'])
                self.assertEqual(r['x'],raw['x'])
                self.assertEqual(r['gap'],raw['gap'])
                self.assertEqual(r['inside'],raw['field']['inside'])
                if r['hp']!=r['rawHp']:
                    self.assertTrue(30<=i<=38 or (27<=i<=29 and j==1))
                    self.assertEqual((r['rawGain'],r['gain'],r['hp']),(2,1,4))
                    self.assertIn('추가 실험',guide.clockline(row,'ko'))
                    self.assertIn('Extra test',guide.clockline(row,'en'))

    def test_exposure_and_activation(self):
        a,b=state(8)
        self.assertEqual((a['hp'],b['hp']),(5,3))
        self.assertFalse(a['off'] or b['off'])
        self.assertEqual([r['hp'] for r in state(11)],[3,5])
        self.assertEqual([r['x'] for r in state(11)],[0.,0.])
        for i in (13,17,22):
            self.assertTrue(all(r['off'] for r in state(i)))
        self.assertEqual([r['hp'] for r in state(13)],[5,5])
        self.assertEqual([r['hp'] for r in state(17)],[3,5])
        self.assertEqual([r['gap'] for r in state(19)],[0.,0.])
        self.assertEqual([r['command'] for r in state(19)],[False,True])
        self.assertEqual([r['hp'] for r in state(19)],[3,5])

    def test_no_intersection_and_real_zoom_gap(self):
        row=score.pose(22,60)
        self.assertEqual([r['gap'] for r in state(22)],[.05,0.])
        for j,r in enumerate(state(22)):
            x,y=score.project(row,j,r['x'])
            u,v=score.project(row,j,3.5)
            scale=score.camera(row)[1]
            self.assertEqual(y,v)
            self.assertAlmostEqual(u-x-sum(model.RADII)*scale,20 if not j else 0)
            self.assertEqual(checks.targets(row,r)[7][0],5 if j else 1)
        self.assertGreater(.05*scale*375/1080,6.9)
        for row in score.poses():
            for j in (0,1):
                r=score.state(row,j)
                a,b=score.project(row,j,r['x'])
                self.assertGreaterEqual(a-141*.25,320)
                self.assertEqual(b,score.BASE[j]+20)
                self.assertGreater(score.project(row,j,0.,0.)[1],b)
                self.assertLess(score.project(row,j,0.,1.)[1],b)

    def test_exact_expiry_tick_and_partial_recovery(self):
        for i,hp in ((3,[5,5]),(4,[3,3]),(29,[5,4]),(32,[3,3]),(33,[4,3]),(34,[4,3]),(37,[4,4])):
            self.assertEqual([r['hp'] for r in state(i)],hp)
        self.assertEqual([r['rawHp'] for r in state(29)],[5,5])
        self.assertEqual([r['rawHp'] for r in state(33)],[5,3])
        a,b=state(33)
        self.assertTrue(a['eligible'] and b['eligible'])
        self.assertEqual([a['remaining'],b['remaining']],[0,0])
        self.assertEqual(score.cells(a),[score.FILL]*3+[score.GAIN,score.EMPTY])
        self.assertEqual(score.cells(b),[score.FILL]*3+[score.LOSS]*2)
        a,b=state(34)
        self.assertFalse(a['eligible'] or b['eligible'])
        self.assertTrue(a['off'] and b['off'])
        self.assertEqual(score.cells(b),[score.FILL]*3+[score.EMPTY]*2)
        self.assertEqual(checks.targets(score.pose(34,60),b)[-1],(21,0xff5144))

    def test_waiting_and_zone_are_independent(self):
        self.assertEqual([r['hp'] for r in state(41,53)],[3,3])
        self.assertEqual([r['hp'] for r in state(41)],[2,3])
        self.assertEqual([r['hp'] for r in state(44)],[4,5])
        self.assertEqual([r['inside'] for r in state(47)],[True,True])
        self.assertEqual([r['inside'] for r in state(48)],[False,True])
        self.assertEqual([r['hp'] for r in state(50,55)],[3,3])
        self.assertEqual([r['hp'] for r in state(50)],[2,3])
        self.assertFalse(any(r['off'] or r['gain'] for r in state(50)))
        self.assertEqual([r['hp'] for r in state(52)],[5,5])
        self.assertEqual([r['x'] for r in state(52)],[0.,3.])

    def test_korean_english_type_and_plaques(self):
        for i,k,lang in product(score.VIEWS,range(61),('ko','en')):
            row=score.pose(i,k)
            labels=guide.layout(row,lang)
            self.assertEqual(len(labels),7 if guide.status(row,0,lang) is None else 9)
            occupied=[]
            for j,(text,x,y,face,_) in enumerate(labels):
                l,a,r,b=rect(text,x,y,face.size)
                self.assertTrue(28<=l<r<=1052,(i,k,text,l,r))
                self.assertGreaterEqual(face.size*375/1080,13.5)
                lo,hi=(0,150) if j<2 else (930,1080) if j==2 else (150,930)
                self.assertTrue(lo<=a<b<=hi,(text,a,b))
                if j>=7:
                    center=score.BASE[j-7]-145
                    self.assertTrue(635<l<r<1019 and center-25<=a<b<=center+25)
                elif j>=3:
                    L,A,R,B=list(guide.plaques(row))[(j-3)//2]
                    self.assertTrue(L<=l and a>=A and R>=r and b<=B,(text,l,a,r,b))
                for L,A,R,B in occupied:
                    self.assertTrue(r<=L or R<=l or a>=B or b<=A,text)
                occupied.append((l,a,r,b))

    def test_missing_masks_cannot_pass(self):
        row=score.pose(33,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['wrong','wrong']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(33)[1]
        with self.assertRaises(AssertionError):
            checks.compare(dict(r,hp=4),r)
        trace=dict(frame=0,pose=row,orientation=1,seconds=1.,crates=2,state=state(33),
                   pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,probeTags=[0]*16,probeRgb=[0]*16)
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertTrue({'Missing surface','Wrong health cell area','Probe failed',
                         'Off-axis marker'}<={p[2] for p in issues})
        self.assertEqual(sum(p[2]=='Probe failed' for p in issues),16)
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(trace,orientation=0),score.MODEL)

    def test_signature_changes(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        traces=[dict(pose=r,state=state(r['id'],r['tick']),orientation=1) for r in rows]
        hashes={f'{i:05}.png':str(r['state']) for i,r in enumerate(traces)}
        issues=[]
        results=checks.comparisons(ids,traces,hashes,issues)
        self.assertEqual(issues,[])
        self.assertEqual(results['cappedAward'],[2,1])
        hashes['%05d.png'%ids[34,60]]=hashes['%05d.png'%ids[33,60]]
        hashes['%05d.png'%ids[55,60]]='changed'
        checks.comparisons(ids,traces,hashes,issues)
        self.assertIn([33,34,'Missing transition'],issues)
        self.assertIn([44,55,'Changed repeated setup'],issues)
        traces[ids[33,60]]['state'][0]['hp']=5
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,traces,hashes,[])


if __name__=='__main__':
    unittest.main()
