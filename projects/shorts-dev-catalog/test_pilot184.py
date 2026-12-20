"""Episode 184. Laboratory checks only, without Unity staging, images, or game clips."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import checks184 as checks
import guide184 as guide
import pilot184 as pilot
import stream184 as model
import score184 as score


def state(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return a+x,b+y,c+x,d+y


class Stream(unittest.TestCase):
    def test_driver_no_game_and_bilingual_hooks(self):
        key,cfg,settings,payload=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),{'Stream184.shader','Pilot184.cs','Stream184.cs','Scene184.cs'})
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(t) for t in payload.splitlines()],score.poses())
        plan=pilot.read(pilot.plan)
        self.assertEqual(len(plan['lines']),58)
        self.assertEqual(len(plan['experiments']),18)
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(cfg['generatedAudio'])
        self.assertTrue(plan['title'].startswith('GTA 5'))
        self.assertEqual(plan['title'].count('#'),5)
        self.assertTrue(plan['title'].endswith('#GTA5'))
        self.assertNotIn('gameShots',plan)
        self.assertEqual(cfg['source'],'C64')

    def test_timelines_and_boundaries(self):
        rows=score.poses()
        self.assertEqual(len(rows),555)
        self.assertEqual(len(score.KEYS),62)
        self.assertEqual(len(rows),len({(r['id'],r['tick']) for r in rows}))
        for i in score.VIEWS:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            samples=[r['clock'] for r in rows if r['id']==i]
            self.assertEqual((samples[0],samples[-1]),(times[0],times[-1]))
            self.assertTrue(all(b-a<=6 for a,b in zip(samples,samples[1:])))
            if i%3!=2:
                self.assertEqual(times[-1],score.pose(i+1,0)['clock'])
        for i,t in score.KEYS:
            if t<60:
                self.assertEqual(score.pose(i,t)['clock'],score.pose(i,60)['clock']-1)
        for args in ((1,0),(57,0),(30,-1),(4,61),(5.,1),(4,False)):
            with self.assertRaises(ValueError):
                score.pose(*args)

    def test_projection_and_traffic_independence(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
        slow,fast=state(4)
        self.assertEqual([r['crossX'] for r in (slow,fast)],[3,3])
        for j,r in enumerate((slow,fast)):
            center=score.front_xy(r,j,3.,.9,60.)
            self.assertEqual(center[0],504)
            x,y=score.map_xy(r,j,3.,60.)
            self.assertTrue(750<x<1034 and abs(y-score.BASE[j])<140)
            _,top=score.front_xy(r,j,3.,1.4,60.)
            self.assertLess(top,center[1])
        self.assertLess(center[1]-score.BASE[1],0)
        with self.assertRaises(ValueError):
            score.front_xy(slow,0,0,0,slow['z'])
        self.assertEqual([r['passed'] for r in state(7)],[4,6])
        self.assertEqual([len(r['ids']) for r in state(7)],[1,1])
        self.assertEqual([len(r['ids']) for r in state(37)],[1,2])

    def test_request_markers_and_work(self):
        for row in score.poses():
            for j,r in enumerate(checks.expected(row,score.MODEL)):
                labels=checks.targets(r)
                self.assertEqual(len(labels),15)
                self.assertEqual(sum(tag in (18,19) for tag,rgb in labels[:8]),r['slots'])
                self.assertEqual(labels[11][0],16 if r['progress']>0 else 17)
                self.assertEqual(labels[12][0],16 if r['progress']==1 else 17)
                if r['ahead']:
                    _,a=score.map_xy(r,j,3.,r['z']+r['ahead'])
                    _,b=score.map_xy(r,j,3.,r['z']+r['sight'])
                    self.assertAlmostEqual((b-a)/3.6,r['ahead']-r['sight'])
                    self.assertGreaterEqual((b-a)*375/1080,12)
        a,b=state(23)
        self.assertEqual((a['k'],b['k']),(300,150))
        self.assertEqual((a['z'],b['z']),(50,50))
        self.assertEqual((a['progress'],b['progress']),(1,.5))
        self.assertEqual((a['missing'],b['missing']),(False,True))

    def test_visibility_and_counterexamples(self):
        before=state(26,58)[1]
        after=state(26)[1]
        self.assertEqual((before['k'],after['k']),(209,210))
        self.assertEqual((before['active'][2],after['active'][2]),(0,1))
        self.assertEqual(after['k']-after['entry'],30)
        self.assertEqual(after['k']-after['needed'],60)
        self.assertEqual([r['speed'] for r in state(10)],[20,0])
        a,b=state(32)
        self.assertEqual(a['z'],b['z'])
        self.assertEqual(a['held'],b['held'])
        self.assertEqual((a['request'],b['request']),(90,150))
        self.assertEqual([r['progress'] for r in (a,b)],[1.,.5])
        for i in (35,41):
            a,b=state(i)
            self.assertEqual(a['sight'],b['sight'])
            self.assertEqual(b['ahead']-b['sight'],40)
            self.assertEqual((a['missing'],b['missing']),(True,False))
        self.assertEqual([r['slots'] for r in state(44)],[3,4])
        self.assertEqual([r['stages'][0] for r in state(45)],[4,5])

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

    def test_bad_readings_fail(self):
        row=score.pose(26,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=['fast','fast']))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=50))
        r=state(26)[1]
        with self.assertRaises(AssertionError):
            checks.compare(dict(r,z=math.nan),r)
        trace=dict(frame=0,pose=row,orientation=1,seconds=3.5,crates=16,state=state(26),
                   pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                   clear=[1024*780-2*240*155]+[0]*47,left=[1080]*48,right=[-1]*48,
                   top=[1080]*48,bottom=[-1]*48,probeTags=[0]*30,probeRgb=[0]*30,
                   windshield=['a'*64,'b'*64])
        _,issues=checks.assess(row,0,trace,score.MODEL)
        self.assertTrue({'Missing surface','Windshield area','Wrong preparation length',
                         'Dashboard probe','Map ruler'}<={p[2] for p in issues})
        self.assertEqual(sum(p[2]=='Dashboard probe' for p in issues),30)
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(trace,orientation=0),score.MODEL)

    def test_signature_changes(self):
        # Synthetic comparisons in RAM only. Nothing written as proof.
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        traces=[]
        hashes={}
        for i,r in enumerate(rows):
            states=checks.expected(r,score.MODEL)
            views=[(s['z'],s['k'],tuple(s['active'])) for s in states]
            traces.append(dict(pose=r,state=states,orientation=-1,windshield=views))
            hashes[f'{i:05}.png']=str(states)
        issues=[]
        results=checks.comparisons(ids,traces,hashes,issues)
        self.assertEqual(results['completion'],210)
        self.assertEqual(issues,[])
        traces[ids[26,60]]['windshield'][1]=traces[ids[26,58]]['windshield'][1]
        hashes['%05d.png'%ids[8,60]]='drift'
        checks.comparisons(ids,traces,hashes,issues)
        self.assertIn([26,'No motion across deadline'],issues)
        self.assertIn([7,8,'Different rendering of matching setups'],issues)
        traces[ids[7,60]]['state'][0]['passed']=5
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,traces,hashes,[])


if __name__=='__main__':
    unittest.main()
