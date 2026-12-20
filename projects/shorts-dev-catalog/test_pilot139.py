"""CPU checks only. No staging, renderer, media reads or artifact writes."""
from copy import deepcopy
from functools import lru_cache
import json
import unittest

import catch139 as m
import checks139 as checks
import guide139 as guide
import pilot139 as pilot
import score139 as score


def sample(i,t=60):
    return checks.expected(score.pose(i,t),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return x+a,y+b,x+c,y+d


class TestStation(unittest.TestCase):
    def test_draft_and_pins(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['source'],'C02')
        self.assertEqual(cfg['count'],len(score.poses()))
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(line) for line in data.splitlines()],score.poses())
        self.assertTrue(settings.decode().strip().endswith('/Cone_1.fbx'))
        self.assertEqual(set(cfg['unity']),{'Station139.cs','Station139.shader','Trial139.cs','Pilot139.cs'})
        plan=pilot.read(pilot.plan)
        self.assertEqual((len(plan['lines']),len(plan['experiments'])),(55,17))
        self.assertIn('nintendo.com',plan['citations'][0]['source'])
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))
        self.assertNotIn('gameShots',plan)

    def test_score_sampling(self):
        rows=score.poses()
        keys={(r['id'],r['tick']) for r in rows}
        self.assertEqual(len(keys),len(rows))
        self.assertLessEqual(len(rows),230)
        self.assertTrue(set(score.KEYS)<=keys)
        self.assertEqual({score.VIEWS[i] for i,_ in score.KEYS},set(range(1,18)))
        for i in score.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=keys)
            if i in score.SWITCH:
                self.assertTrue({(i,23),(i,24)}<=keys)
            clocks=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(clocks,sorted(clocks))
            self.assertLessEqual(max(y-x for x,y in zip(clocks,clocks[1:])),1)
        for i,needed in [(4,[28,29,30]),(5,[30,31,32,33]),(13,[0,10,20,28]),
                         (14,[28,29]),(41,[28,29,30]),(44,[28,29,30]),(47,[29,30,31])]:
            self.assertTrue(set(needed)<={r['clock'] for r in rows if r['id']==i})

    def test_invalid_cases(self):
        for i,t in ((1,60),(2,1),(54,0),(55,1),(25,-1),(26,61),(31.,5),(45,True)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for patch in (dict(helped=1),dict(z=44),dict(side=True)):
            with self.assertRaises(AssertionError):
                checks.validate_pose(dict(score.pose(4,60),**patch))
        self.assertFalse(checks.matches(True,1))
        self.assertFalse(checks.matches([28,29],[28,30]))
        self.assertFalse(checks.matches(float('nan'),0.))

    def test_actual_miss_and_replay(self):
        self.assertGreater(sample(3)['height'],0)
        self.assertLess(sample(5)['height'],0)
        self.assertEqual(sample(4)['screenGap'],-8.5)
        self.assertEqual(sample(4)['gap'],5)
        for i in (8,20,23,26,52,53):
            r=sample(i)
            self.assertEqual(r['ballA'],dict(x=540,y=364))
            self.assertEqual(r['ballB'],dict(x=840,y=760))
            self.assertEqual(r['gap'],5)
            self.assertEqual(r['contact'],0)
        self.assertEqual([sample(i)['outcome'] for i in (52,53)],[0,2])

    def test_arrow_is_not_an_assist(self):
        self.assertEqual(sample(9),sample(10))
        self.assertEqual(sample(21),sample(22))
        self.assertEqual([score.pose(i,60)['arrow'] for i in (9,10,11,12,13,14,21,22)],[0,1,1,1,1,0,1,0])
        self.assertEqual([sample(i)['trayZ'] for i in (11,12,13,14)],[0,0,10,10])
        self.assertEqual([sample(i)['outcome'] for i in (11,14,17,18)],[0,1,1,0])
        self.assertEqual(sample(14)['decision'],29)
        self.assertEqual(sample(17)['distance'],40)
        for t in range(61):
            r=score.pose(14,t)
            self.assertEqual(r['judge'],int(r['clock']>=29))

    def test_four_rejections(self):
        self.assertEqual([sample(i)['outcome'] for i in (26,28,29,32,33,35,37,38)],[2,0,0,0,2,0,2,0])
        self.assertFalse(sample(28)['overlap'])
        self.assertTrue(sample(29)['overlap'])
        self.assertEqual(sample(29)['depthGap'],5)
        self.assertTrue(sample(32)['overlap'])
        self.assertFalse(sample(32)['nearby'])
        self.assertFalse(sample(35)['clear'])
        self.assertEqual(sample(38)['ballB']['x']-sample(37)['ballB']['x'],8)

    def test_jump_state(self):
        self.assertEqual(sample(40)['jumps'][:5],[15467,-1,-1,-1,1])
        self.assertEqual(sample(41)['jumps'][0],0)
        self.assertEqual(sample(43)['jumps'][2],28)
        self.assertEqual(sample(46)['jumps'][4:6],[0,1])
        self.assertEqual(sample(47)['jumps'][2],30)
        self.assertEqual(sample(48)['jumps'][:4],[15467,15467,28,-1])
        self.assertEqual(sample(49)['jumps'][:4],[23333,7867,28,-1])
        self.assertEqual(sample(50)['jumps'][2:],[28,30,0,0,0,1])

    def test_projected_silhouettes_and_jump_heights(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                checks.validate_pose(row)
                exp=checks.expected(row,score.MODEL)
                if row['judge']:
                    self.assertGreaterEqual(exp['outcome'],0)
                ls=checks.lenses(row)
                for lane,lens in enumerate(ls):
                    x,y=exp['ball'+'AB'[lane]].values()
                    r=10*lens[3]
                    self.assertTrue(28<=x-r<x+r<=1052,(i,t,x,r))
                    lo,hi=(150,930) if len(ls)==1 else (540,930) if lane else (150,540)
                    self.assertTrue(lo<=y-r<y+r<=hi,(i,t,y,r))
                if not ls:
                    for height in exp['jumps'][:2]:
                        if height>=0:
                            self.assertGreater(748-(height/1000+34)*4.7,150)
                if row['board']:
                    self.assertNotIn(1,checks.visible(row,exp))
                    self.assertIn(3,checks.visible(row,exp))

    def test_camera_axes_and_occlusion(self):
        for lens in checks.lenses(score.pose(8,60)):
            lo,hi=(checks.project([0,h,0],lens) for h in (0,10))
            self.assertLess(hi['y'],lo['y'])
        a=sample(8)
        self.assertAlmostEqual(a['ballB']['x']-a['trayB']['x']-(m.BALL+m.TRAY)*8,40)
        self.assertGreater(40*375/1080,13)
        # Entire front-facing silhouette is behind the opaque board.
        lens=checks.lenses(score.pose(35,60))[0]
        q=sample(35)['ballA']
        left,right,bottom,top,z=m.PANEL
        lo=checks.project([left,top,z],lens)
        hi=checks.project([right,bottom,z],lens)
        for k in ('x','y'):
            self.assertLess(lo[k],q[k]-80)
            self.assertGreater(hi[k],q[k]+80)

    def test_validation_rejects_wrong_physics_or_masks(self):
        row=score.pose(49,60)
        exp=sample(49)
        # Synthetic counters test the validator. They are never capture evidence.
        tags=checks.visible(row,exp)
        counts=[tags.get(t,0) for t in range(20)]
        data=dict(exp,frame=0,pose=row,orientation=1,
                  pixels=[1080**2-sum(counts)]+counts[1:],safe=[1024*780-sum(counts)]+counts[1:],
                  top=[195]*20,left=[100]*20,bottom=[890]*20,right=[970]*20)
        for j,k in enumerate((12,13)):
            data['top'][k]=round(748-(m.COS*(data['jumps'][j]/1000+27)+7)*4.7)
        def issues(trace):
            return checks.assess(row,0,trace,score.MODEL)[1]
        self.assertFalse(issues(data))
        for k,j,v in [('jumps',2,30),('top',13,400),('safe',14,1),('left',9,12)]:
            bad=deepcopy(data)
            bad[k][j]=v
            self.assertTrue(issues(bad))
        self.assertTrue(issues(dict(data,orientation=0)))

    def test_cue_text_and_375_scale(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                for lang in ('ko','en'):
                    lines=guide.layout(row,lang)
                    self.assertEqual(len(lines),2)
                    for j,(text,x,y,face,color) in enumerate(lines):
                        a,b,c,d=rect(text,x,y,face.size)
                        self.assertTrue(45<=a<c<=1035,(i,text))
                        lo,hi=(930,1080) if j else (0,150)
                        self.assertTrue(lo+10<=b<d<=hi-10)
                        self.assertGreaterEqual(375*face.size/1080,16)

    def test_cross_shot_checks(self):
        ids={}
        trace=[]
        hashes={}
        for i in score.VIEWS:
            ids[i,60]=len(trace)
            hashes[f'{len(trace):05}.png']=str(i)
            trace.append(dict(sample(i),pixels=[0 if i in (34,35) else 1,0 if i in (34,35) else 1,1,1,1],orientation=1))
        flags=[]
        checks.comparisons(ids,trace,hashes,flags)
        self.assertFalse(flags)
        hashes['00000.png']=hashes['00001.png']
        trace[ids[34,60]]['pixels'][1]=1
        trace[ids[53,60]]['pixels'][2]=0
        checks.comparisons(ids,trace,hashes,flags)
        self.assertEqual(len(flags),3)


if __name__=='__main__':
    unittest.main()
