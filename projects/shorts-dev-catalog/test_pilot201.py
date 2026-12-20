"""201 CPU regressions. All diagnostic fixtures remain local to each test."""
import json
import math
import unittest
from unittest.mock import patch

import checks201 as checks
import aisle201 as model
import guide201 as guide
import pilot201 as driver
import score201 as score


class AislePilot(unittest.TestCase):
    def test_read_only_preflight_and_game_boundary(self):
        with patch('native_square.capture',side_effect=AssertionError), \
             patch('native_square.reserve',side_effect=AssertionError), \
             patch('native_square.write_once',side_effect=AssertionError), \
             patch('native_square.subprocess.Popen',side_effect=AssertionError):
            key,cfg,settings,data=driver.prepare()
        self.assertEqual(key,driver.digest(json.dumps(cfg,sort_keys=True).encode())[:16])
        self.assertEqual(cfg['source'],'C11')
        self.assertEqual(cfg['references'],['C11'])
        self.assertEqual(cfg['count'],499)
        self.assertEqual(cfg['score'],driver.digest(data))
        self.assertEqual([json.loads(v) for v in data.splitlines()],score.poses())
        self.assertEqual(len(cfg['titles']),64)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['generatedAudio'])
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        draft=driver.read(driver.plan)
        self.assertEqual(len(draft['refmap']['C11']),7)
        self.assertEqual(draft['title'].split()[-1],'#에이지오브엠파이어2')
        self.assertTrue(all(not v['confirmed'] for v in draft['gameCandidates'].values()))
        self.assertIn('스타크래프트',draft['lines'][9]['ko'])
        self.assertIn('StarCraft',draft['lines'][9]['en'])
        self.assertNotIn('StarCraft',draft['title'])
        self.assertIn('다른 유닛',draft['lines'][16]['ko'])
        self.assertEqual(len(draft['experiments']),18)

    def test_clock_and_command_edges(self):
        rows=score.poses()
        ids=[(r['id'],r['tick']) for r in rows]
        self.assertEqual(ids,sorted(set(ids)))
        self.assertEqual(len(score.KEYS),64)
        self.assertTrue(set(score.KEYS)<=set(ids))
        self.assertEqual({r['view'] for r in rows},set(range(1,19)))
        for r in rows:
            checks.validate_pose(r)
        for case,must in dict(ordinary=(69,70),haul=(70,71,83,84,85,97,98,167,168),
            stop=(83,84,85,97,98),queue=(55,56),gather=(56,84,168),
            walkthrough=(75,76,77,103,104,105,131,132,133,188),
            wall=(63,64,65),air=(83,84)).items():
            self.assertTrue(set(must)<={r['clock'] for r in rows if r['scene']==case},case)
        for i in score.VIEWS:
            clocks=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(clocks,sorted(clocks))
            self.assertLessEqual(max(b-a for a,b in zip(clocks,clocks[1:])),2)
        for args in ((2,0),(57,0),(3,False),(4,-1),(22,61),(25,1.1)):
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(AssertionError,checks.validate_pose,dict(rows[0],clock=1))
        self.assertRaises(ValueError,checks.expected,rows[0],{})

    def test_rig_planted_feet_both_directions_and_recovery(self):
        for case in model.SCENES:
            previous=[]
            for t in range(189):
                units=score.state({'scene':case,'clock':t})['units']
                for j,u in enumerate(units):
                    if u['kind']!='worker':
                        continue
                    feet=u['feet']
                    self.assertEqual(min(feet[1::2]),0)
                    self.assertLessEqual(max(feet[1::2]),.075)
                    if not previous:
                        continue
                    old=previous[j]
                    planted=0
                    for f in (0,2):
                        if feet[f+1]==old['feet'][f+1]==0:
                            a=old['x']+old['facing']*old['feet'][f]
                            b=u['x']+u['facing']*feet[f]
                            self.assertAlmostEqual(a,b,places=7)
                            planted+=1
                    self.assertTrue(planted,(case,t,j))
                previous=units
        for i,speed in ((20,1.5),(26,-1.5),(29,0)):
            u,v=score.state(score.pose(i,60))['units']
            self.assertEqual((u['vx'],v['vx']),(speed,-speed))
            self.assertEqual((u['cargo'],v['cargo']),(False,True))
            self.assertEqual((u['facing'],v['facing']),(1,-1))
            self.assertEqual((u['rgb'],v['rgb']),(score.CYAN,score.GOLD))
        self.assertGreater((score.SIGNS[1]-score.SIGNS[0]-50)*375/1080,3)

    def test_exact_masks_against_point_sampling(self):
        def brute(r):
            counts=[0]*5
            for y in range(710,886):
                gy=(y+.5-score.ROW)/score.SCALE
                for x in range(28,1052):
                    gx=(x+.5-540)/score.SCALE
                    code=0
                    for j,u in enumerate(r['units']):
                        if math.hypot(gx-u['x'],gy)<=.35:
                            code+=1<<j
                    if r['wall'] and abs(gx)<=.15:
                        self.assertEqual(code,0)
                        code=4
                    counts[code]+=1
            counts[0]+=1024*(247-176)
            return tuple(counts)
        for i in (8,18,19,20,34,40,47,50):
            r=score.state(score.pose(i,60))
            self.assertEqual(checks.footprint(r),brute(r))
        masks=[checks.footprint(score.state(score.pose(i,60))) for i in (17,18,19,20)]
        both=[m[3] for m in masks]
        self.assertEqual(both[0],0)
        self.assertTrue(all(a<b for a,b in zip(both,both[1:])))
        self.assertEqual(masks[-1][1:3],(0,0))
        self.assertGreater(both[-1]*(375/1080)**2,1300)
        self.assertEqual(checks.probe(score.state(score.pose(8,60))),[31,32])
        self.assertEqual(checks.probe(score.state(score.pose(20,60))),[33,33])
        self.assertEqual(checks.probe(score.state(score.pose(47,60))),[31])

    def test_orders_guard_solid_and_airborne(self):
        for i,t,expect in [(39,60,'move'),(40,60,'gather'),(43,60,'move'),
                           (47,60,'gather'),(50,60,'rally')]:
            r=score.state(score.pose(i,t))
            self.assertEqual(r['units'][0]['job'],expect)
            if i<47:
                self.assertEqual(r['units'][1]['kind'],'guard')
                self.assertEqual(r['units'][1]['x'],0.)
                self.assertEqual(r['test'],expect=='move')
            if i==47:
                self.assertEqual(r['block'],'wall')
                self.assertTrue(r['units'][0]['ignore'])
                self.assertEqual(checks.footprint(r)[4],9152)
            if i==50:
                self.assertFalse(r['overlap'] or r['test'])
                self.assertTrue(r['aligned'])
                self.assertTrue(all(u['height']==2.5 for u in r['units']))
        for i in (32,33):
            r=score.state(score.pose(i,60))
            self.assertEqual(r['gap'],0.)
            self.assertEqual(r['block'],'unit' if i==32 else 'none')

    def test_guide_bounds_in_two_languages(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    texts=guide.layout(r,lang)
                    self.assertEqual(len(texts),5)
                    for j,(s,x,y,font,ink) in enumerate(texts):
                        l,a,h,b=font.getbbox(s)
                        self.assertGreaterEqual(font.size,43)
                        self.assertTrue(28<=l+x<h+x<=1052)
                        if j<2:
                            self.assertTrue(0<y+a<y+b<150)
                        elif j==2:
                            self.assertTrue(930<y+a<y+b<1080)
                        else:
                            self.assertTrue(606<=y+a<y+b<=674)
                            self.assertTrue(x+h<535 if j==3 else x+l>=545)
        self.assertRaises(ValueError,guide.layout,score.pose(5,60),'zz')

    def test_empty_masks_and_tampered_command_are_rejected(self):
        row=score.pose(26,60)
        state=score.state(row)
        bad=dict(frame=0,orientation=1,pose=row,seconds=1.4,state=state,crates=2,
                 pixels=[1080**2]+[0]*47,clear=[1024*712]+[0]*47,safe=[1024*780]+[0]*47,
                 left=[1080]*48,right=[-1]*48,top=[1080]*48,bottom=[-1]*48,
                 centres=[0,0],markTags=[0,0],markRgb=[0,0],wings=[2,1])
        item,flags=checks.assess(row,0,bad,score.MODEL)
        self.assertTrue(item['recovering'])
        for kind in ('Motion sign','Coverage','Map centres','Footprint areas','Worker identity'):
            self.assertTrue(any(kind in f for f in flags))
        state['units'][0]['ignore']=True
        self.assertRaises(AssertionError,checks.assess,row,0,bad,score.MODEL)

    def test_changes_and_replays_using_only_symbolic_states(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        trace=[dict(state=score.state(r),orientation=-1) for r in rows]
        symbols={f'{i:05}.png':trace[i]['state'] for i in range(len(rows))}
        flags=[]
        result=checks.comparisons(ids,trace,symbols,flags)
        self.assertEqual(flags,[])
        self.assertEqual(result['coincidence'],84)
        self.assertFalse(result['gameImplementationMeasured'])
        symbols[f'{ids[55,60]:05}.png']=symbols[f'{ids[54,60]:05}.png']
        checks.comparisons(ids,trace,symbols,flags)
        self.assertIn([54,55,'Missing visual change'],flags)
        self.assertIn([20,55,'Changed repeated experiment'],flags)


if __name__=='__main__':
    unittest.main()
