"""CPU-only checks. No staging, images, production jobs or engine invocation."""
import json
import math
import unittest
from functools import lru_cache
from itertools import product

import climb140 as model
import checks140 as checks
import guide140 as guide
import pilot140 as pilot
import score140 as score


def sample(i,tick=60):
    return checks.expected(score.pose(i,tick),score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return x+a,y+b,x+c,y+d


class Review(unittest.TestCase):
    def test_preflight_and_game_exclusion(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['source'],'C03')
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(x) for x in data.splitlines()],score.poses())
        self.assertEqual(len(settings.splitlines()),1)
        self.assertTrue(settings.decode().strip().endswith('/Barrel_1_1.fbx'))
        self.assertEqual(set(cfg['unity']),{'Bay140.cs','Bay140.shader','BayScene140.cs',
                                            'Winch140.cs','Pilot140.cs'})
        spec=pilot.read(pilot.plan)
        self.assertEqual((len(spec['lines']),len(spec['experiments'])),(55,17))
        self.assertEqual([r['cues'] for r in spec['experiments']],[list(c) for c in score.CUES])
        self.assertTrue(all(r['ko'].strip() and r['en'].strip() for r in spec['lines']))
        self.assertEqual(len(set(spec['title'].split()[-5:])),5)
        self.assertIn('타이탄폴 2',spec['title'])
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(spec['gameCandidates']),{'G1','G2'})
        self.assertFalse(any(g['confirmed'] for g in spec['gameCandidates'].values()))

    def test_clock_edges(self):
        for i in score.VIEWS:
            a,b=score.TIMES[i//3-1][i%3:i%3+2]
            times=[score.clock(i,t) for t in range(61)]
            self.assertEqual([times[0],times[-1]],[a,b])
            self.assertEqual(times,sorted(times))
            self.assertLessEqual(max(y-x for x,y in zip(times,times[1:])),2)
        for i,t in ((2,0),(54,0),(55,20),(0,0),(6,-1),(4,61),(7.,7),(8,False)):
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_poses_and_event_sampling(self):
        poses=score.poses()
        keys={(p['id'],p['tick']) for p in poses}
        self.assertEqual((len(poses),len(keys),len(score.KEYS)),(209,209,51))
        self.assertTrue(set(score.KEYS)<=keys)
        for i in score.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=keys)
            self.assertTrue(set(score.PIVOTS.get(i,()))<={r['clock'] for r in poses if r['id']==i})
        for v,needed in ((2,[23,24,29,30]),(3,range(30,36)),(5,[203,204]),(6,range(204,211)),
                         (7,[210,211,226,237,246]),(8,[251,324]),(10,[224,238]),
                         (11,[253,330]),(12,[183,203,204]),(13,[204,209,210]),
                         (14,[210,226,246]),(16,[417,418]),(17,[474,480,516,540])):
            self.assertTrue(set(needed)<={r['clock'] for r in poses if r['view']==v})

    def test_first_reel_and_delayed_modules(self):
        self.assertEqual([sample(i)[0]['pads'] for i in (6,7,8)],[[0,-1],[0,-1],[-1,1]])
        self.assertEqual([sample(i)[0]['departed'] for i in (9,10,11)],[0,1,31])
        self.assertEqual([checks.expected(r,score.MODEL)[0]['departed'] for r in score.poses()
                          if r['id']==11 and 32<=r['clock']<=35],[3,7,15,31])
        self.assertIn('1 / 5',guide.titles(score.pose(10,60))[1])
        self.assertIn('5 / 5',guide.titles(score.pose(11,60))[1])

    def test_corner_length_and_ceiling(self):
        self.assertEqual([sample(i)[0]['support'] for i in (17,18,19,20)],[3,3,3,2])
        self.assertEqual([sample(i)[0]['mode'] for i in (19,20)],[[2,2],[0,3]])
        self.assertAlmostEqual((score.clock(20,60)-score.clock(17,60))/model.HZ,.1)
        arm=[score.state(0,k)['arms'][1] for k in range(210,247)]
        self.assertTrue(all(a['tip']==model.plate(3)['point'] for a in arm))
        self.assertTrue(all(a['length']>b['length'] for a,b in zip(arm,arm[1:])))
        self.assertEqual([round(arm[j]['length']*100,1) for j in (0,-1)],[99.2,36.1])
        self.assertIn('36.1cm',guide.titles(score.pose(23,60))[1])
        self.assertGreater(sample(49)[0]['angles'][-1],0.)
        self.assertEqual(sample(50)[0]['angles'],[0.]*5)
        checks.compare(sample(53)[0]['centres'][:3],[2.55,2.70,0.])

    def test_isolated_swing(self):
        for i in range(27,36):
            for t in (0,30,60):
                left,right=sample(i,t)
                self.assertEqual((left['trial'],right['trial']),(2,3))
                self.assertEqual(left['centres'],right['centres'])
                self.assertEqual((left['command'],right['command']),(-1.,-1.))
                self.assertEqual(left['pads'],[2,3])
                self.assertEqual(right['pads'],[2,3] if score.clock(i,t)<210 else [-1,3])
        self.assertEqual([round((sample(i)[1]['cable'][18]-.38)*100,1) for i in (31,32,33)],
                         [20.9,-11.4,6.3])
        for i,d in [(31,'오른쪽'),(32,'왼쪽'),(33,'오른쪽'),(35,'1mm 미만')]:
            row=score.pose(i,60)
            self.assertIn('점선 원',guide.words(row)[1])
            self.assertIn(d,guide.titles(row)[1])
        self.assertNotIn('점선 원',guide.words(score.pose(29,60))[1])

    def test_remove_one_plate(self):
        before,after=score.pose(36,60),score.pose(37,0)
        self.assertEqual((before['clock'],after['clock']),(183,183))
        self.assertEqual((before['trials'],after['trials']),([0,0],[0,1]))
        self.assertEqual(sample(36)[1]['cable'],sample(37,0)[1]['cable'])
        success,miss=sample(38)
        self.assertEqual(success['cable'],miss['cable'])
        self.assertEqual([success['pads'],miss['pads']],[[2,3],[2,-1]])
        self.assertEqual([s['support'] for s in sample(41)],[2,1])
        checks.compare([s['centres'][1] for s in sample(43)],[2.7,2.25])
        self.assertTrue(all(sample(i)[1]['command']==-1. for i in range(39,45)))

    def test_reject_inconsistent_or_corrupt_measurements(self):
        row=score.pose(41,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,trials=[0,0]))
        with self.assertRaises(ValueError):
            checks.expected(row,dict(score.MODEL,hz=30))
        ref=sample(41)[0]
        for k,v in [('support',True),('pads',[2,3]),('mode',[0,2]),('command',math.nan),
                    ('cable',ref['cable'][:-1]),('links',[0.]*5),('angles',[0.]*5)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(ref,**{k:v}),ref)

    def test_flat_sequence_and_orientation_change_rejected(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        samples=[dict(orientation=1,state=checks.expected(r,score.MODEL)) for r in rows]
        duplicate={f'{i:05}.png':'duplicate' for i in range(len(rows))}
        issues=[]
        values=checks.comparisons(ids,samples,duplicate,issues)
        self.assertEqual(values['contact'],[[2,3],[2,-1]])
        self.assertEqual(len(issues),15)
        self.assertTrue(all(item[-1]=='Missing change' for item in issues))
        samples[-1]['orientation']=-1
        with self.assertRaises(AssertionError):
            checks.comparisons(ids,samples,duplicate,[])

    def test_projection_sign_and_swept_clearances(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            checks.validate_pose(row)
            cx,cy,scale,yaw,pitch=score.camera(row['view'])
            for j,trial in enumerate(row['trials']):
                u,v=score.project(row,j,(cx,cy,0))
                self.assertEqual((u,v),(540 if len(row['trials'])==1 else (278,802)[j],540))
                self.assertGreater(score.project(row,j,(cx+.2,cy,0))[0],u)
                self.assertLess(score.project(row,j,(cx,cy+.2,0))[1],v)
                for arm in score.state(trial,row['clock'])['arms']:
                    if arm['fixed']<0:
                        continue
                    x,y,z=arm['tip']
                    for d,b in product((-.149,.149),repeat=2):
                        p=(x,y+b,z+d) if arm['fixed']<3 else (x+b,y,z+d)
                        self.assertGreater(checks.clearance(row,j,p),80)
                if trial==3 and row['view'] in (10,11):
                    a,b=map(math.radians,(yaw,pitch))
                    axis=(-math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b))
                    rest=score.state(3,row['clock'])['arms'][0]['equilibrium']
                    mark=[x+.076*d for x,d in zip(rest,axis)]
                    self.assertLess(math.dist(score.project(row,j,mark),score.project(row,j,rest)),1e-9)

    def test_all_status_plates_and_captions(self):
        for i,t,lang in product(score.VIEWS,range(61),('ko','en')):
            row=score.pose(i,t)
            occupied=[]
            for j,(text,x,y,face,_) in enumerate(guide.layout(row,lang)):
                l,a,r,b=rect(text,x,y,face.size)
                self.assertTrue(28<=l<r<=1052,(i,t,text,l,r))
                self.assertGreaterEqual(face.size*375/1080,13)
                lo,hi=(0,150) if j<2 else (930,1080) if j==2 else (150,930)
                self.assertTrue(lo<=a<b<=hi,(text,a,b))
                if j>=3:
                    self.assertTrue(any(L<=l and a>=A and R>=r and b<=B for L,A,R,B in
                                        guide.plaques(row)),(text,l,a,r,b))
                for L,A,R,B in occupied:
                    self.assertTrue(r<=L or R<=l or a>=B or b<=A,text)
                occupied.append((l,a,r,b))


if __name__=='__main__':
    unittest.main()
