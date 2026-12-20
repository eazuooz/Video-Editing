"""Source and readback controls for the toy generator. No rendering or staging."""
import json
import math
import re
import unittest
from itertools import product

import checks185 as checks
import guide185 as guide
import pilot185 as pilot
import score185 as score
import seed185 as model


class TinyArchipelago(unittest.TestCase):
    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],308)
        self.assertEqual(len(set(score.KEYS)),74)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#마인크래프트'))
        self.assertEqual([json.loads(line) for line in data.splitlines()],
                         [dict(pose=r) for r in score.poses()])

    def test_feedback_register(self):
        for i,before,after in ((7,17,357),(8,357,374),(9,374,74),(10,74,1571),(11,1571,71)):
            self.assertEqual([score.register(score.pose(i,t)) for t in (29,30)],[before,after])
        self.assertEqual([score.register(score.pose(12,t)) for t in (0,15,45)],[71,8,85])
        self.assertEqual(checks.digits(score.pose(14,60)),
                         [0,0,127,109,7,102,7,6,63,127,127,109])
        self.assertEqual(checks.digits(score.pose(47,60)),[6,7,109,102])
        self.assertEqual(score.expected(score.pose(27,60))['variants'],[2,3,0,1])

    def test_native_tables_and_locations(self):
        source=(pilot.P/'Scene185.cs.txt').read_text('utf8')
        def array(name):
            match=re.search(r'int\[\] '+name+r'=\{([0-9, -]+)\}',source)
            self.assertIsNotNone(match)
            return tuple(map(int,match[1].split(',')))
        self.assertEqual(array('Steps'),tuple(x+7*z for x,z in model.RING))
        self.assertEqual(array('Sites'),tuple(24+x+7*z for x,z in model.SITES))
        self.assertEqual(array('Digits'),checks.BITS)
        for r in score.poses():
            e=score.expected(r)
            g=checks.geometry(r)
            self.assertEqual(g['calls'],[x['value'] for x in model.frame(r['kind'],r['clock'])['calls']])
            for j,p in enumerate(e['panels']):
                h=e['grids'][j]
                self.assertEqual(len(h),49)
                if p['peak']:
                    self.assertEqual(h.index(3),24+array('Steps')[p['draws'][1]%8])
                for who in ('tree','enemy'):
                    k=g[who][j]
                    if p[who]:
                        self.assertEqual(h[k],p[who]['level'])
                    else:
                        self.assertEqual(k,-1)

    def test_comparison_order(self):
        def geo(i,t=60):
            return checks.geometry(score.pose(i,t))
        self.assertEqual(geo(3,0),geo(5))
        self.assertEqual(geo(17)['grid'].count(1),24)
        self.assertEqual(geo(16)['grid'].count(1),21)
        self.assertEqual(geo(35)['grid'][:49],geo(35)['grid'][49:])
        self.assertEqual(geo(35)['tree'],geo(35)['enemy'][::-1])
        self.assertEqual(geo(38)['calls'],geo(41)['calls'])
        self.assertEqual(geo(38)['grid'][:49],geo(41)['grid'][49:])
        self.assertEqual(geo(38)['grid'][49:],geo(41)['grid'][:49])
        board=geo(44)
        self.assertEqual(len(board['diff']),16)
        self.assertEqual(sum(not board['grid'][i] or not board['grid'][i+49] for i in board['diff']),6)
        for k in ('grid','tree','enemy','centres'):
            self.assertEqual(geo(49)[k],geo(52)[k])
        self.assertNotEqual(geo(49)['calls'],geo(52)['calls'])

    def test_motion_and_clearance(self):
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            e=score.expected(r)
            for j,p in enumerate(e['panels']):
                cam=score.camera(r,j)
                cx,cy,s,_,angle=cam
                w,h=4.08*s,4.08*s*math.sin(math.radians(angle))
                self.assertTrue(28<cx-w and cx+w<1052 and 150<cy-h and cy+h+.24*s*math.cos(math.radians(angle))<930)
                if len(e['panels'])==2:
                    self.assertTrue(cy-h>275 and cy+h+10<781)
                for key,radius,top in [('tree',.54,1.66),('enemy',.48,.84)]:
                    actor=p[key]
                    if not actor:
                        continue
                    x,y=score.project(cam,actor['x'],checks.height(actor['level'])+.008+top,actor['z'])
                    self.assertTrue(28<x-radius*s<x+radius*s<1052 and y-radius*s>150)
                    if len(e['panels'])==2:
                        self.assertGreater(y-radius*s,275)
                if i in (19,20,22,23,24,25):
                    places=model.RING if i<=20 else p['slots']
                    points=[score.project(cam,x,checks.height(e['grids'][j][24+x+7*z]),z) for x,z in places]
                    self.assertGreater(min(math.dist(a,b) for a,b in product(points,repeat=2) if a!=b),60)

    def test_phone_guides(self):
        seen=set()
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            for lang in ('ko','en'):
                key=(guide.words(r,lang),tuple(guide.boards(r,lang)))
                if key in seen:
                    continue
                seen.add(key)
                bounds=[]
                for word,x,y,face,_ in guide.layout(r,lang):
                    a,b,c,d=face.getbbox(word)
                    left,top,right,bottom=x+a,y+b,x+c,y+d
                    self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                    self.assertGreaterEqual(face.size*375/1080,12.8)
                    if len(bounds)<3:
                        self.assertTrue(bottom<150 or top>930)
                    elif top<500:
                        self.assertTrue(201<=top<bottom<=275)
                    else:
                        self.assertTrue(781<=top<bottom<=855 and left>135 and right-left<=286)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_false_readback_and_bad_clocks(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(44,60)
        for change in (dict(kind='swap'),dict(view=1),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        state=dict(checks.geometry(r),pins=[])
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=2,state=state,samples=[0]*98,marks=[],digits=[],
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Missing object','Orientation fiducial','Wrong top surface',
                         'Changed cell markers'}<={q[1] for q in flags})
        state['tree']=[-1,-1]
        with self.assertRaises(AssertionError):
            checks.assess(r,0,rec,model.report())
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
