"""CPU checks on all review phases. No editor, files staged or media generated."""
from functools import lru_cache
from itertools import product
import json
import math
import unittest

import blend144 as model
import score144 as score
import guide144 as guide
import checks144 as checks
import pilot144 as pilot


def sample(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return x+a,y+b,x+c,y+d


class Track(unittest.TestCase):
    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['source'],'C10')
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(x) for x in data.splitlines()],score.poses())
        self.assertEqual(len(settings.splitlines()),1)
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        self.assertEqual(set(cfg['unity']),{'Track144.cs','Track144.shader','Scene144.cs','Pilot144.cs'})
        spec=pilot.read(pilot.plan)
        self.assertEqual((len(spec['lines']),len(spec['experiments'])),(58,18))
        self.assertEqual([r['cues'] for r in spec['experiments']],[list(range(i,i+3)) for i in range(3,57,3)])
        self.assertTrue(all(r['ko'].strip() and r['en'].strip() for r in spec['lines']))
        self.assertEqual(len(set(spec['title'].split()[-5:])),5)
        self.assertTrue(spec['title'].endswith('#렉페스트'))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(spec['gameCandidates']),{'G1','G2'})
        self.assertFalse(any(g['confirmed'] for g in spec['gameCandidates'].values()))
        self.assertFalse(score.MODEL['measuredNetwork'] or score.MODEL['gameInternals'])

    def test_ticks_and_poses(self):
        poses=score.poses()
        keys={(r['id'],r['tick']) for r in poses}
        self.assertEqual((len(poses),len(keys),len(score.KEYS)),(216,216,54))
        self.assertTrue(set(score.KEYS)<=keys)
        for i in score.VIEWS:
            a,b=score.TIMES[i//3-1][i%3:i%3+2]
            times=[score.clock(i,t) for t in range(61)]
            self.assertEqual([times[0],times[-1]],[a,b])
            self.assertEqual(times,sorted(times))
            self.assertEqual(set(times),set(range(a,b+1)))
            self.assertTrue({(i,0),(i,30),(i,60)}<=keys)
            self.assertTrue(set(score.PIVOTS.get(i,()))<={r['clock'] for r in poses if r['id']==i})
        for i,t in ((2,0),(57,0),(58,20),(0,0),(6,-1),(4,61),(7.,7),(8,False)):
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_common_impact(self):
        for k in range(0,19):
            example=next(r for i in range(3,12) for t in range(61)
                         if (r:=score.pose(i,t))['clock']==k)
            for j in range(3):
                kind,p,q=score.measure(example,j)
                back=score.centre(example,j)-.30
                self.assertEqual(kind,7)
                self.assertLessEqual(p,back)
                self.assertEqual(p==back,k==12)
        self.assertEqual([r['vx'] for r in sample(8)],[6.,4.,2.])
        self.assertEqual([r['x'] for r in sample(11)],[.60,.40,.20])

    def test_advance_only_the_sample(self):
        self.assertTrue(all(r['age']==-1 for r in sample(13)))
        a,ref,b=sample(14)
        self.assertEqual([r['age'] for r in (a,ref,b)],[12,-1,12])
        self.assertEqual((ref['from'],ref['to']),(.4,1.2))
        self.assertEqual([r['simulation'] for r in (a,ref,b)],[1.2]*3)
        self.assertEqual((a['offset'],b['offset']),(.6,-.6))
        for t in (0,30,60):
            mid=sample(16,t)[1]
            self.assertEqual(mid['x'],1.2)
            self.assertAlmostEqual(mid['to'],.4+t*.8/60)
        self.assertEqual([r['meter'] for r in sample(20)],[2,0,2])

    def test_handoff_instantaneous_vs_gradual(self):
        old=sample(22)[0]
        quick=sample(23)[0]
        gradual=sample(24)[0]
        self.assertEqual((old['x'],quick['x'],gradual['x']),(1.7,1.2,1.8))
        self.assertEqual((quick['correction'],gradual['correction']),(-.6,-.6))
        self.assertEqual((quick['step'],gradual['step']),(-.5,.1))
        self.assertEqual([r['x'] for r in sample(28)],[2.3,2.,1.7])
        self.assertEqual([r['x'] for r in sample(29)],[2.8]*3)
        both=sample(30)
        self.assertEqual([r['role'] for r in both],[0,1,0])
        self.assertEqual([r['meter'] for r in both],[3,0,3])
        self.assertEqual((both[0]['from'],both[2]['from']),(1.7,1.7))
        self.assertEqual((both[0]['to'],both[2]['to']),(1.2,1.8))

    def test_long_delay_and_reversal(self):
        self.assertEqual([r['x'] for r in sample(35)],[4.8,3.2,3.2])
        self.assertEqual([r['x'] for r in sample(39,0)],[4.8,3.2,4.8])
        ticks={r['clock']:r for r in score.poses() if r['view']==13}
        for t in range(66,80):
            fast,ref,slow=checks.expected(ticks[t],score.MODEL)
            self.assertEqual(fast['simulation'],ref['x'])
            self.assertEqual(slow['simulation'],ref['x'])
            self.assertLess(fast['step'],0.)
            self.assertGreater(slow['step'],0.)
            self.assertEqual(fast['age'],slow['age'])
            self.assertGreater(ref['vx'],0.)
        self.assertAlmostEqual(sample(36)[0]['x']-sample(38)[0]['x'],.30787037)
        self.assertEqual([r['x'] for r in sample(42)],[4.8,4.8,5.6])
        self.assertEqual([r['x'] for r in sample(44)],[6.4]*3)

    def test_gate_and_wall_are_not_three_events(self):
        for cue,seen in [(47,[False]*3),(48,[True,False,False]),(49,[True,False,False]),
                         (50,[True,True,False]),(51,[True]*3)]:
            records=sample(cue)
            self.assertEqual([r['gateSeen'] for r in records],seen)
            self.assertEqual([r['gateOn'] for r in records],[False,seen[1],False])
            self.assertEqual([r['gateNow'] for r in records],[False,cue==50,False])
            self.assertEqual([r['meter'] for r in records],[5,5,5])
            for r in records:
                self.assertAlmostEqual(r['to']-r['x'],.30)
        for i,j,marker in ((48,0,'+2.2cm'),(50,1,'0cm'),(51,2,'+1.0cm')):
            labels=list(guide.local(score.pose(i,60),'ko'))
            self.assertEqual(labels[2*j+1][0],marker)
        self.assertEqual([r['wallNow'] for r in sample(54)],[False,True,False])
        self.assertEqual([r['front'] for r in sample(54)],[8.30]*3)
        self.assertEqual([r['vx'] for r in sample(56)],[0.]*3)
        self.assertFalse(any(r['wallNow'] for r in sample(55)))

    def test_vertical_orientation_and_bar_clearance(self):
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            checks.validate_pose(r)
            cx,scale=score.camera(r['view'])
            for j in range(3):
                x,y=score.project(r,j,cx)
                self.assertEqual((x,y),(625,342+228*j))
                self.assertGreater(score.project(r,j,cx+.2)[0],x)
                self.assertLess(score.project(r,j,cx,.1)[1],y)
                self.assertLess(score.project(r,j,cx,0,.1)[1],y)
                # Envelope of the roof, cargo, tyres and markers at phone width.
                self.assertLess((.346*.60+.112*.80)*scale,104)
                self.assertGreaterEqual(.6*scale*375/1080,46)
                self.assertLess(y+92,930)
                self.assertGreater(y-114,150)
        row=score.pose(38,60)
        a=sample(38)[0]
        u,v=(score.project(row,0,x)[0] for x in (a['from'],a['to']))
        self.assertGreater((u-v)*375/1080,26)

    def test_all_glyphs_widths_and_lane_margins(self):
        for i,t,lang in product(score.VIEWS,range(61),('ko','en')):
            row=score.pose(i,t)
            occupied=[]
            labels=guide.layout(row,lang)
            self.assertEqual(len(labels),9)
            for j,(text,x,y,face,_) in enumerate(labels):
                l,a,r,b=rect(text,x,y,face.size)
                self.assertTrue(28<=l<r<=1052,(i,t,text,l,r))
                self.assertGreaterEqual(face.size*375/1080,12.8)
                lo,hi=(0,150) if j<2 else (930,1080) if j==2 else (150,930)
                self.assertTrue(lo<=a<b<=hi,(text,a,b))
                if j>=3:
                    L,A,R,B=list(guide.plaques(row))[(j-3)//2]
                    self.assertTrue(L<=l and a>=A and R>=r and b<=B,(text,l,a,r,b))
                for L,A,R,B in occupied:
                    self.assertTrue(r<=L or R<=l or a>=B or b<=A,text)
                occupied.append((l,a,r,b))

    def test_reject_bad_pose_or_clock_and_flat_capture(self):
        r=score.pose(50,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(r,bothA=True))
        with self.assertRaises(ValueError):
            checks.expected(r,dict(score.MODEL,hz=30))
        master=sample(50)[1]
        for field,value in [('lane',True),('front',2.0),('gateNow',False),('vx',math.nan)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(master,**{field:value}),master)
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=1,pose=r,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        issues=[]
        values=checks.comparisons(ids,samples,duplicate,issues)
        self.assertEqual(values['visibleGate'],[34,42,45])
        self.assertEqual(len(issues),19)
        self.assertTrue(all(row[-1]=='Missing change' for row in issues))
        samples[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_blank_masks_cannot_claim_a_gate_crossing(self):
        row=score.pose(50,60)
        x,scale=score.camera(row['view'])
        empty=[0]*48
        record=dict(pose=row,state=sample(50),frame=0,orientation=1,crates=3,
                    cx=x,scale=scale,seconds=42/60,top=empty,left=empty,right=empty,
                    bottom=empty,pixels=[1080**2]+empty[1:],safe=[1024*780]+empty[1:],clear=empty)
        _,errors=checks.assess(row,0,record,score.MODEL)
        self.assertTrue(any(e[1:4]==[1,'Area',11] for e in errors))
        self.assertTrue(any(e[1:4]==[0,'X',3] for e in errors))
        self.assertTrue(any(e[1:4]==[2,'Area',9] for e in errors))
        with self.assertRaises(AssertionError):
            checks.assess(row,0,dict(record,orientation=0),score.MODEL)


if __name__=='__main__':
    unittest.main()
