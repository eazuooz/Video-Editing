"""Offline tests for the new scene. No video, editor, raster output or staging."""
from copy import deepcopy
from functools import lru_cache
import json
import re
import unittest

import checks143 as checks
import guide143 as guide
import pilot143 as pilot
import score143 as score
import trace143 as m


def sample(line,t=60):
    return checks.expected(score.pose(line,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    l,t,r,b=guide.font(size).getbbox(text)
    return x+l,y+t,x+r,y+b


class Production(unittest.TestCase):
    def test_pilot_pins(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['source'],'C07')
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(s) for s in data.splitlines()],score.poses())
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        self.assertEqual(set(cfg['unity']),{'Pilot143.cs','Scene143.cs','Raster143.cs','Scene143.shader'})
        self.assertFalse(cfg['gameplayIncluded'])
        plan=pilot.read(pilot.plan)
        self.assertEqual((len(plan['lines']),len(plan['experiments'])),(55,17))
        self.assertIn('jordanmechner.com',plan['docs'][0])
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertFalse(plan.get('gameShots'))
        self.assertEqual(checks.controlled(),plan['controlled'])

    def test_motion_clock_and_sampling(self):
        rows=score.poses()
        keys={(r['id'],r['tick']) for r in rows}
        self.assertEqual(len(keys),len(rows))
        self.assertLessEqual(len(rows),230)
        self.assertTrue(set(score.KEYS)<=keys)
        self.assertEqual({score.VIEWS[i] for i,t in score.KEYS},set(range(1,18)))
        for i in score.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=keys)
            if i in score.SWITCH:
                self.assertTrue({(i,23),(i,24)}<=keys)
            t=[score.clock(i,t) for t in range(61)]
            self.assertEqual(t,sorted(t))
            self.assertLessEqual(max(y-x for x,y in zip(t,t[1:])),1)
        for view,required in [(1,[5,14,15,16]),(2,[14,15,16]),(5,[12,13,14,15]),
                              (7,[24,30,42,44,45]),(8,[45,46,54,55]),(17,[15,16,30,44,45])]:
            self.assertTrue(set(required)<={r['clock'] for r in rows if r['view']==view})

    def test_reject_unsupported_poses(self):
        for i,t in [(1,0),(2,0),(54,0),(55,0),(4,-1),(6,61),(7.,0),(18,True)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for change in (dict(upper=[0]*57),dict(align=False),dict(marksA=list(m.KEYS))):
            with self.assertRaises(AssertionError):
                checks.validate_pose(dict(score.pose(17,60),**change))
        self.assertFalse(checks.same([1,2],[True,2]))
        self.assertFalse(checks.same([0],[0,1]))

    def test_equal_budget_and_single_change(self):
        rows=checks.controlled()
        self.assertEqual(rows['lastContact'],[15,12,12])
        self.assertEqual(rows['apex'],[30,30,24])
        self.assertEqual(rows['landing'],[45,45,55])
        self.assertEqual([k for k,pair in enumerate(zip(m.KEYS,score.SWAP)) if pair[0]!=pair[1]],[2])
        self.assertEqual([sample(i)['soleA'] for i in (14,15,16,17)],[0,2222222,4444444,6666667])
        self.assertEqual(sample(17)['soleB'],0)
        for t in range(30,61):
            self.assertEqual(score.joints('swap',t),score.joints('keys',t))
        self.assertEqual([sample(19)['hipA'],sample(19)['hipB']],[96000000]*2)
        self.assertEqual(sample(20)['soleA'],sample(20)['soleB'])

    def test_separate_three_change_experiment(self):
        self.assertEqual(score.pose(14,60)['marksA'],list(score.SWAP))
        self.assertEqual(score.pose(21,60)['marksA'],list(m.MISSED))
        self.assertEqual([sample(i)['hipA'] for i in (21,22)],[91200000,86400000])
        self.assertEqual(sample(22)['hipB'],96000000)
        self.assertGreater(sample(23)['soleA'],0)
        self.assertEqual((sample(23)['soleB'],sample(26)['soleA']),(0,0))

    def test_csharp_joint_and_capsule_contract(self):
        source=(pilot.P/'Raster143.cs.txt').read_text('utf-8')
        coded=[tuple(map(int,row)) for row in re.findall(r'\{(\d+),(\d+),(\d+)\}',source)]
        intended=[(score.JOINTS.index(a),score.JOINTS.index(b),r) for a,b,r in m.RODS]
        self.assertEqual(coded,intended)
        self.assertEqual(score.JOINTS[7],'nearToe')
        # Independent check of integer transport. Rounding the 3D samples for
        # JsonUtility must not change any covered cell in a traced image.
        for name in ('source','keys'):
            for t in range(61):
                raw=score.joints(name,t)
                xy=[(38+raw[i]/2000000,88-raw[i+1]/2000000) for i in range(0,len(raw),3)]
                mask=set()
                for a,b,r in coded:
                    x,y=xy[a]
                    u,v=xy[b]
                    dx,dy=u-x,v-y
                    n=dx*dx+dy*dy
                    for j in range(int(min(y,v)-r/2),int(max(y,v)+r/2)+1):
                        for i in range(int(min(x,u)-r/2),int(max(x,u)+r/2)+1):
                            s,w=i+.5-x,j+.5-y
                            q=min(1,max(0,(s*dx+w*dy)/n)) if n else 0
                            if (s-q*dx)**2+(w-q*dy)**2<=r*r/4:
                                mask.add((i,j))
                self.assertEqual(mask,m._silhouette(name,t))

    def test_trace_and_restore(self):
        for i in (30,31,32,33,34):
            self.assertEqual(sample(i)['soleA'],0)
        self.assertEqual([sample(i)['floorWhite'] for i in (31,34,51,52,53)],[0,18,18,0,18])
        self.assertEqual([score.pose(35,t)['showSpeck'] for t in (23,24)],[1,0])
        self.assertEqual(sample(37)['white'],519)
        self.assertEqual(sample(38)['restored'],241)
        self.assertEqual(sample(38)['white'],760)
        self.assertEqual(sample(36)['spans'],sample(38)['spans'])
        for i in (37,38,40,44,47):
            ex=sample(i)
            self.assertEqual(sum((r&255)-((r>>8)&255) for r in ex['spans']),ex['white'])

    def test_pin_moves_copy_only(self):
        self.assertEqual([sample(i)['endColumn'] for i in (42,43,44,45,46,47)],[47,50,44,47,47,47])
        self.assertEqual([sample(i)['soleA'] for i in range(42,48)],[0]*6)
        self.assertEqual(score.pose(45,23)['pin'],score.pose(45,24)['pin'])
        self.assertNotEqual(sample(45,23)['spans'],sample(45,24)['spans'])
        self.assertEqual(sample(47)['spans'],sample(34)['spans'])

    def test_toe_and_plate_framing(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                k=row['lens']
                checks.validate_pose(row)
                if k>=6:
                    continue
                for lane in range(2 if k in (2,3,4) else 1):
                    f=checks.foot(row,lane)
                    top,bottom=(150,930) if k not in (2,3,4) else (150+lane*384,529+lane*384)
                    self.assertTrue(top<f['bottom']<=f['floor']<bottom)
                    self.assertTrue(56<f['right']<1024,(i,t,f))
                    if k in (1,2,4):
                        self.assertTrue(100<f['edge']<942,(i,t,f))
                if k in (5,7):
                    ex=checks.expected(row,score.MODEL)
                    x0=807-(38+row['lower'][0]/2000000)*7 if k==5 else 92
                    y0=(804 if k==5 else 820)-88*7
                    for packed in ex['spans']:
                        y,a,b=packed>>16,(packed>>8)&255,packed&255
                        self.assertTrue((561 if k==5 else 56)<=x0+7*a<x0+7*b<=1024)
                        self.assertTrue(166<=y0+7*y<y0+7*(y+1)<=915)
        for i,minGap in ((8,24),(17,32),(25,47),(50,12)):
            pt=checks.foot(score.pose(i,60),0)
            self.assertGreater((pt['floor']-pt['bottom'])*375/1080,minGap)
        a=checks.foot(score.pose(7,60),0)
        self.assertGreater((a['edge']-a['right'])*375/1080,19)

    def test_guide_text_375(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                for lang in ('ko','en'):
                    labels=guide.layout(row,lang)
                    self.assertEqual(len(labels),2)
                    for j,(text,x,y,face,color) in enumerate(labels):
                        a,b,c,d=rect(text,x,y,face.size)
                        lo,hi=(930,1080) if j else (0,150)
                        self.assertTrue(45<=a<c<=1035 and lo+10<=b<d<=hi-10)
                        self.assertGreaterEqual(face.size*375/1080,16)

    def test_checks_reject_bad_samples(self):
        # Artificial counters exercise the validator only, never a review artifact.
        row=score.pose(38,30)
        ex=sample(38,30)
        needs=checks.visible(row,ex)
        counts=[needs.get(k,0) for k in range(20)]
        counts[9]=ex['strong']*49
        counts[10]=ex['restored']*49
        mock=dict(ex,frame=0,pose=row,orientation=1,left=[60]*20,right=[998]*20,
                  top=[180]*20,bottom=[910]*20,pixels=[1080**2-sum(counts)]+counts[1:],
                  safe=[1024*780-sum(counts)]+counts[1:])
        def issues(data):
            return checks.assess(row,0,data,score.MODEL)[1]
        self.assertFalse(issues(mock))
        for key,j,value in [('spans',2,0),('top',9,80),('safe',10,0)]:
            bad=deepcopy(mock)
            bad[key][j]=value
            self.assertTrue(issues(bad))
        self.assertTrue(issues(dict(mock,orientation=0)))
        self.assertTrue(issues(dict(mock,restored=0)))

    def test_comparison_failures(self):
        rows=score.poses()
        index={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        trace=[dict(checks.expected(r,score.MODEL),orientation=-1) for r in rows]
        hashes={f'{i:05}.png':str(i) for i in range(len(rows))}
        flags=[]
        checks.comparisons(index,trace,hashes,flags)
        self.assertFalse(flags)
        trace[index[17,60]]['soleA']=0
        trace[index[47,60]]['endColumn']=50
        hashes[f'{index[37,60]:05}.png']=hashes[f'{index[38,60]:05}.png']
        checks.comparisons(index,trace,hashes,flags)
        self.assertEqual(len(flags),3)


if __name__=='__main__':
    unittest.main()
