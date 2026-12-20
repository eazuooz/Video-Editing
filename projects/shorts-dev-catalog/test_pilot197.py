"""197 CPU regressions. All diagnostic fixtures remain local to each test."""
import json
import math
import unittest
from unittest.mock import patch

import checks197 as checks
import gate197 as model
import guide197 as guide
import pilot197 as driver
import score197 as score


class GatePilot(unittest.TestCase):
    def test_read_only_preflight_and_both_references(self):
        with patch('native_square.capture',side_effect=AssertionError), \
             patch('native_square.reserve',side_effect=AssertionError), \
             patch('native_square.write_once',side_effect=AssertionError), \
             patch('native_square.subprocess.Popen',side_effect=AssertionError):
            key,cfg,settings,data=driver.prepare()
        self.assertEqual(key,driver.digest(json.dumps(cfg,sort_keys=True).encode())[:16])
        self.assertEqual(cfg['source'],'B56')
        self.assertEqual(cfg['references'],['B56','C53'])
        self.assertEqual(cfg['count'],466)
        self.assertEqual(cfg['score'],driver.digest(data))
        self.assertEqual([json.loads(v) for v in data.splitlines()],score.poses())
        self.assertEqual(len(cfg['titles']),64)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['generatedAudio'])
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        draft=driver.read(driver.plan)
        self.assertEqual([len(draft['refmap'][s]) for s in cfg['references']],[6,7])
        self.assertEqual(draft['title'].split()[-1],'#스플릿게이트')
        self.assertTrue(all(not v['confirmed'] for v in draft['gameCandidates'].values()))

    def test_clock_and_unique_assignment(self):
        rows=score.poses()
        ids=[(r['id'],r['tick']) for r in rows]
        self.assertEqual(ids,sorted(set(ids)))
        self.assertEqual(len(score.KEYS),70)
        self.assertTrue(set(score.KEYS)<=set(ids))
        self.assertEqual({r['view'] for r in rows},set(range(1,19)))
        self.assertTrue(set(range(35,62))<={r['clock'] for r in rows if r['width']==200})
        for r in rows:
            checks.validate_pose(r)
            s=score.state(r)
            self.assertEqual(len(s['marks']),36 if r['duplicate'] else 18)
            self.assertEqual(s['handoff'],s['centre']==0)
            for side in (0,1):
                centres=s['marks'][0::3]
                self.assertEqual(sum((x>=540)==bool(side) for x in centres),
                                 6 if r['duplicate'] else s['counts'][side])
            for x,y,a in zip(*[iter(s['marks'])]*3):
                self.assertGreater(2*a*375/1080,5.5)
                if 36<=r['clock']<=60 and not r['duplicate']:
                    self.assertGreater(2*a*375/1080,12)
        for args in ((2,0),(57,0),(3,False),(4,-1),(22,61),(25,1.1)):
            self.assertRaises(ValueError,score.pose,*args)

    def test_stationary_and_linked_cameras(self):
        for t in range(61):
            fixed=score.state(score.pose(11,t))
            self.assertAlmostEqual(fixed['beacon'][0],540.)
            r=score.pose(14,t)
            s=score.state(r)
            eye=r['eyeCm']/100
            self.assertAlmostEqual(s['virtualEye'][2],5-eye)
            # Project the aperture point from the original room, without the
            # virtual camera. It must land on the same pixel as the red beacon.
            expected=model.project(model.sight(eye)['camera'],[eye/2,1.5,0])
            self.assertAlmostEqual(s['beacon'][0],540+.8*(expected[0]-540))
        for x in (-1.2,0,1.2):
            self.assertTrue(model.sight(x)['visible'])
        self.assertEqual(model.sight(target=(3.2,.15,3))['cut'],'wall')
        self.assertEqual(model.sight(target=(0,.2,-.9))['cut'],'behindExit')
        src=(driver.P/'Gate197.shader.txt').read_text('utf8')
        self.assertIn('if(mode==2)',src)
        self.assertIn('clip(min(1-abs(hit.x),1.5-abs(hit.y)))',src)
        self.assertIn('if(mode==3 && _Film197.z<.5)clip(side)',src)

    def test_trolley_pose_velocity_and_camera_handoff(self):
        states=[score.state(score.pose(i,60)) for i in (22,23,26,33,34)]
        self.assertEqual([s['lengths'] for s in states],[[120,0],[115,5],[60,60],[5,115],[0,120]])
        self.assertEqual(states[2]['counts'],[3,3])
        before,after=[score.state(score.pose(i,60)) for i in (28,29)]
        self.assertEqual([before['centre'],after['centre']],[-5,0])
        self.assertEqual([before['owner'],after['owner']],['A','B'])
        self.assertEqual(before['riderEye'],before['sourceEye'])
        self.assertEqual(after['riderEye'],after['virtualEye'])
        self.assertAlmostEqual(math.dist(before['virtualEye'],after['virtualEye']),.05)
        checks.compare(before['beacon'][:2],after['beacon'][:2])
        checks.compare(model.turn(before['velocity']),after['velocity'])
        checks.compare(model.turn(before['up']),after['up'])
        self.assertEqual(score.state(score.pose(38,60))['predicted'],[0.,0.,1.5])
        checks.compare(score.state(score.pose(41,60))['predicted'],[3*math.sqrt(3)/4,.75,0.])
        finish=score.state(score.pose(53,60))
        self.assertAlmostEqual(finish['position'][1]-after['position'][1],1.2)
        self.assertAlmostEqual(math.dist(after['position'],finish['position']),2.4)

    def test_different_openings_at_same_view(self):
        for i,width,stationary in ((44,0,True),(47,100,True),(50,200,False)):
            row=score.pose(i,60)
            r=score.state(row)
            self.assertEqual((row['width'],r['stopped']),(width,stationary))
            self.assertEqual(r['clearance'],width/2-70)
            self.assertEqual(r['sourceEye'],[0.,1.5,-3.])
            self.assertEqual(r['beacon'][:2],[540.,380.])
            self.assertEqual(r['lengths'],[120,0] if stationary else [0,120])
        for tick in range(61):
            self.assertEqual(score.pose(42,tick)['clock'],score.pose(45,tick)['clock'])
            self.assertEqual(score.pose(45,tick)['clock'],score.pose(48,tick)['clock'])

    def test_guide_bounds_in_two_languages(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    texts=guide.layout(r,lang)
                    self.assertEqual(len(texts),5)
                    for j,(s,x,y,font,ink) in enumerate(texts):
                        l,a,h,b=font.getbbox(s)
                        self.assertGreaterEqual(font.size,40)
                        self.assertTrue(28<=l+x<h+x<=1052)
                        if j<2:
                            self.assertTrue(0<y+a<y+b<150)
                        elif j==2:
                            self.assertTrue(930<y+a<y+b<1080)
                        else:
                            self.assertTrue(606<=y+a<y+b<=674)
                            self.assertTrue(x+h<535 if j==3 else x+l>=545)
        self.assertRaises(ValueError,guide.layout,score.pose(5,60),'zz')

    def test_no_empty_visibility_or_wrong_tags(self):
        row=score.pose(26,60)
        state=score.state(row)
        # Intentionally empty masks, only the rejection paths are tested.
        trace=dict(frame=0,orientation=1,pose=row,seconds=.8,state=state,crates=1,
                   pixels=[1080**2]+[0]*47,clear=[1024*712]+[0]*47,safe=[1024*780]+[0]*47,
                   left=[1080]*48,right=[-1]*48,top=[1080]*48,bottom=[-1]*48,
                   target=0,markTags=[0]*6,markRgb=[0]*6)
        item,flags=checks.assess(row,0,trace,score.MODEL)
        self.assertEqual(item['counts'],[3,3])
        self.assertTrue(any('Lamp identity' in f for f in flags))
        self.assertTrue(any('Coverage' in f for f in flags))
        self.assertTrue(any('Beacon or arrow centre' in f for f in flags))
        state['lengths'][0]=61
        self.assertRaises(AssertionError,checks.assess,row,0,trace,score.MODEL)

    def test_repeated_and_distinct_setups(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        trace=[dict(state=score.state(r),orientation=-1) for r in rows]
        # Compare symbolic inputs locally. No images or logs are created.
        symbols={f'{i:05}.png':tuple(v for k,v in r.items() if k not in ('id','view','tick'))
                 for i,r in enumerate(rows)}
        flags=[]
        result=checks.comparisons(ids,trace,symbols,flags)
        self.assertEqual(flags,[])
        self.assertEqual(result['handoff'],48)
        symbols[f'{ids[23,60]:05}.png']=symbols[f'{ids[22,60]:05}.png']
        checks.comparisons(ids,trace,symbols,flags)
        self.assertTrue(flags)


if __name__=='__main__':
    unittest.main()
