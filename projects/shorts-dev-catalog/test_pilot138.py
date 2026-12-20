"""Lightweight CPU-only tests for the episode 138 camera, measurements and cues."""
import json
from functools import lru_cache
import unittest

import atlas138 as m
import checks138 as checks
import guide138 as guide
import pilot138 as pilot
import score138 as score


def sample(i,t=60):
    row=score.pose(i,t)
    return checks.expected(row,score.MODEL)


@lru_cache(None)
def rect(text,x,y,size):
    a,b,c,d=guide.font(size).getbbox(text)
    return x+a,y+b,x+c,y+d


class Review(unittest.TestCase):
    def test_pins_and_scripts(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['source'],'B95')
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(x) for x in data.splitlines()],score.poses())
        self.assertTrue(settings.decode().strip().endswith('/Rock_A_1.fbx'))
        self.assertEqual(set(cfg['unity']),{'Valley138.shader','Valley138.cs','Relief138.cs','Pilot138.cs'})
        plan=pilot.read(pilot.plan)
        self.assertEqual((len(plan['lines']),len(plan['experiments'])),(55,17))
        self.assertEqual(len(set(plan['title'].split()[-5:])),5)
        self.assertIn('0 A.D.',plan['title'])
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(plan['gameCandidates']),{'G1','G2'})
        self.assertTrue(all(not g['confirmed'] for g in plan['gameCandidates'].values()))

    def test_clock_and_exclusions(self):
        for i in score.VIEWS:
            a,b=score.SPANS[i//3-1][i%3]
            times=[score.clock(i,t) for t in range(61)]
            self.assertEqual([times[0],times[-1]],[a,b])
            self.assertEqual(times,sorted(times))
            self.assertLessEqual(max(y-x for x,y in zip(times,times[1:])),3)
        for i,t in ((2,0),(54,0),(55,20),(0,0),(6,-1),(4,61),(7.0,7),(8,False)):
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_sampling_pivots(self):
        poses=score.poses()
        self.assertEqual(len(poses),len({(r['id'],r['tick']) for r in poses}))
        keys={(p['id'],p['tick']) for p in poses}
        self.assertTrue(set(score.KEYS)<=keys)
        for i in score.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=keys)
        for i,need in score.PIVOTS.items():
            self.assertTrue(set(need)<={r['clock'] for r in poses if r['id']==i})
        for v,need in ((2,[15,45,75,104,105,134,135,165,194,195]),(5,[344,345,346]),
                       (7,[390,420]),(8,[450,480,510]),(12,range(966,1086,15)),
                       (15,range(1162,1235,6)),(16,range(1254,1339,12))):
            self.assertTrue(set(need)<={r['clock'] for r in poses if r['view']==v})

    def test_renderer_split_product(self):
        # C# uses two 32-bit halves for an exact high product without BigInteger.
        for seed in (0,332,333,(1<<64)-1):
            rng=m.Stream(seed)
            x=seed
            for n in [17,11]*16+[14,14,3,1,2]:
                x=(x*6364136223846793005+1442695040888963407)%(1<<64)
                high=((x>>32)*n+(((x&0xffffffff)*n)>>32))>>32
                self.assertEqual(high,rng.draw(n))

    def test_nearest_wave_and_integer_tie(self):
        self.assertEqual([sample(9,0)['assigned'],sample(10)['assigned']],[5,315])
        self.assertEqual([sample(i)['owner'][154] for i in (14,15,16,17)],[2,2,0,0])
        self.assertEqual([sample(i)['queryX'] for i in (14,16,17)],[1680,1800,1920])
        self.assertIn('동점',guide.titles(score.pose(16,60))[1])
        self.assertNotIn('동점',guide.titles(score.pose(15,60))[1])
        self.assertEqual([sample(i)['borders'] for i in (11,20)],[52,59])
        self.assertEqual(sample(20)['changed'],29)
        self.assertEqual([sample(i)['visible'] for i in (6,7,8)],[3,3,5])

    def test_biomes_and_candidates(self):
        self.assertEqual(score.pose(23,60)['blocked'],1)
        self.assertEqual(score.pose(24,60)['zones'],[-1]*5)
        self.assertEqual(score.pose(25,60)['zones'],[1,-1,-1,-1,-1])
        self.assertEqual(score.pose(26,60)['zones'],[1,0,0,2,2])
        self.assertEqual(score.pose(27,60)['places'],[-1 if i else 4 for i in range(4)])
        self.assertEqual(score.pose(29,60)['candidates'],1+2+8)
        self.assertEqual(score.pose(32,60)['places'],[4,0,2,1])
        self.assertEqual([sample(i)['crossings'] for i in (33,34,35)],[0,2,4])
        self.assertEqual(sample(38)['links'],8)
        self.assertEqual(score.pose(38,60)['roads'],[])

    def test_route_and_replay(self):
        self.assertIsNot(score.WORLD,score.REPLAY)
        self.assertEqual(sample(3),sample(53))
        self.assertEqual([sample(i)['steps'] for i in (41,43,46)],[1,5,13])
        self.assertEqual([sample(i)['cost'] for i in (41,43,46)],[4,26,24])
        self.assertEqual(score.pose(46,60)['ghost'],score.pose(43,60)['active'])
        self.assertEqual(score.pose(4,60)['ghost'],score.pose(46,60)['active'])
        self.assertEqual(sample(49,0)['reached'],1<<4)
        self.assertEqual(sample(50)['reached'],31)
        self.assertEqual((sample(53)['edges'],sample(53)['total']),(38,58))

    def test_detect_bad_counters(self):
        row=score.pose(43,60)
        with self.assertRaises(AssertionError):
            checks.validate_pose(dict(row,active=row['active'][1:]))
        expected=sample(43)
        for k,value in [('cost',25),('owner',[0]*315),('steps',True),('planned',[4,0,1,2])]:
            with self.assertRaises(AssertionError):
                checks.match(dict(expected,**{k:value}),expected)

    def test_ground_and_screen_axes(self):
        for r in score.poses():
            checks.validate_pose(r)
            x,y=checks.project(r,10,0,7)
            self.assertGreater(checks.project(r,11,0,7)[0],x)
            self.assertLess(checks.project(r,10,0,8)[1],y)
            self.assertLess(checks.project(r,10,.3,7)[1],y)
            if r['view'] in (13,14,15):
                for c in r['active']+r['ghost']:
                    X,Z=m.coord(c)
                    a,b=checks.project(r,X,.3*score.WORLD['levels'][c]+.39,Z)
                    self.assertTrue(120<=a<=960 and 240<=b<=815,(a,b))
        for i in (12,14,15,16,17):
            self.assertEqual([j for j,_,_ in guide.badges(score.pose(i,60))],[0,2])
        self.assertEqual(list(guide.badges(score.pose(42,60))),[])

    def test_native_caption_widths_and_positions(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                for lang in ('ko','en'):
                    labels=guide.layout(row,lang)
                    occupied=[]
                    for j,(text,x,y,face,colour) in enumerate(labels):
                        l,a,r,b=rect(text,x,y,face.size)
                        self.assertTrue(28<=l<r<=1052,(i,t,text,l,r))
                        self.assertGreaterEqual(face.size,38 if j<3 else 34)
                        lo,hi=(0,150) if j<2 else (930,1080) if j==2 else (150,930)
                        self.assertTrue(lo<=a<b<=hi,(text,a,b))
                        for L,A,R,B in occupied:
                            self.assertTrue(r<=L or R<=l or a>=B or b<=A,text)
                        occupied.append((l,a,r,b))


if __name__=='__main__':
    unittest.main()
