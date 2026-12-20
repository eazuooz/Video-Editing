"""CPU preflight of the swing storyboard. No game, editor or rendered footage."""
from copy import deepcopy
from itertools import product
import json
import unittest
from math import dist,hypot

import checks195 as checks
import guide195 as guide
import pilot195 as pilot
import score195 as score
import swing195 as model


def geometry(i,t=60):
    return checks.geometry(score.pose(i,t))[0]


class Teddy(unittest.TestCase):
    def test_prepare(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],376)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['source'],'B40')
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertEqual(len(spec['refmap']['B40']),8)
        self.assertTrue(spec['title'].endswith('#저스트코즈4'))
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        samples=[json.loads(row) for row in data.splitlines()]
        self.assertEqual([row['pose'] for row in samples],score.poses())
        for row in samples:
            self.assertEqual(set(row),{'pose','pivot','latch'})
            if row['pose']['kind']:
                latch,pivot=model.anchors(row['pose']['kind'])
                self.assertEqual(row['latch'],list(latch))
                self.assertEqual(row['pivot'],list(pivot))

    def test_fan_and_ranking(self):
        for t,n in ((0,1),(20,3),(40,5),(60,7)):
            self.assertEqual(len(geometry(7,t)['plane']),3*n)
        self.assertEqual(geometry(8)['rays'],[2,3])
        self.assertEqual(geometry(9,29),geometry(8))
        self.assertEqual(geometry(9,30)['rays'],[])
        self.assertEqual(len(geometry(14,29)['probes']),0)
        pts=geometry(14,30)['probes']
        self.assertEqual(len(pts),6)
        self.assertGreater(min(dist(pts[a:a+2],pts[b:b+2]) for a,b in ((0,2),(0,4),(2,4))),145)
        scores=geometry(17)['scores']
        self.assertEqual([round(s,2) for s in scores[6::7]],[87.,85.07,85.05])
        self.assertEqual(scores[:3],list(model.LATCH))

    def test_independent_releases(self):
        self.assertEqual(geometry(25),geometry(40))
        self.assertEqual(geometry(32),geometry(33,0))
        self.assertEqual(geometry(35),geometry(56))
        self.assertEqual(geometry(38,0),geometry(39,0))
        for i in (31,37,39,45):
            before,after=[score.expected(score.pose(i,t)) for t in (29,30)]
            self.assertEqual(before['position'],after['position'])
            self.assertEqual(before['velocity'],after['velocity'])
            self.assertEqual(before['latch'],after['latch'])
            self.assertNotEqual(before['pivot'],after['pivot'])
            self.assertEqual(before['tick'],0)
        for i,x in ((25,2),(28,-2),(35,0),(38,1),(40,2)):
            self.assertEqual(geometry(i)['bottom']['x'],x)
        self.assertAlmostEqual(geometry(35)['length'],5.)
        self.assertAlmostEqual(geometry(35)['visible'],29**.5)

    def test_crossings_and_shortening(self):
        self.assertGreaterEqual(geometry(44,1)['clearance'],0)
        self.assertLess(geometry(44,2)['clearance'],0)
        for i in (25,28,35,38,40,44,46,50,52):
            r=score.pose(i,60)
            f=score.expected(r)
            self.assertLessEqual(f['angle'],0.)
            self.assertGreater(model.frame(r['kind'],r['clock']-1)['angle'],0.)
            self.assertLess(abs(f['bottom'][1]-f['position'][1]),.002)
        self.assertEqual(geometry(46)['bottom']['y']-.25,.25)
        for i,pct in ((50,18.3),(52,35.3)):
            a=score.expected(score.pose(i,0))
            b=score.expected(score.pose(i,60))
            self.assertEqual(a['length'],b['length'])
            self.assertEqual(round(100*(1-b['visible']/a['visible']),1),pct)

    def test_lenses_and_marks(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            f=score.expected(row)
            geo,tags=checks.geometry(row)
            self.assertEqual(len(geo['probes']),len(tags)*2)
            for x,y in zip(geo['probes'][::2],geo['probes'][1::2]):
                self.assertTrue(50<x<1030 and 170<y<910)
            if f is None:
                continue
            lens=score.lens(row)
            body=.25*lens[2]+6
            x,y=geo['centres'][4:6]
            self.assertTrue(28<x-body and x+body<1052 and 150<y-body and y+body<930)
            if row['view'] in score.SIDE:
                self.assertAlmostEqual(dist(geo['centres'][:2],[x,y]),lens[2]*f['length'])
            if row['view'] in score.PLAN:
                self.assertAlmostEqual(x,540+137*f['position'][0])
            for k in range(0,len(tags)*2,2):
                self.assertGreater(hypot(geo['probes'][k]-x,geo['probes'][k+1]-y),body+16)
            if tags==[7,8]:
                self.assertGreater(dist(geo['probes'][:2],geo['probes'][2:4]),40)
            if row['view'] in (16,17):
                self.assertLess(x+body,628)
                self.assertLessEqual(90*f['visible'],342)

    def test_phone_labels(self):
        seen=set()
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            for lang in ('ko','en'):
                key=(guide.words(row,lang),tuple(guide.boards(row,lang)))
                if key in seen:
                    continue
                seen.add(key)
                bounds=[]
                for word,x,y,face,_ in guide.layout(row,lang):
                    a,b,c,d=face.getbbox(word)
                    left,top,right,bottom=x+a,y+b,x+c,y+d
                    self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                    self.assertGreaterEqual(face.size*375/1080,12.8)
                    if len(bounds)<3:
                        self.assertTrue(bottom<150 or top>930)
                    elif row['view'] in (4,5):
                        self.assertTrue(left>570 and bottom<339+188*(len(bounds)-3))
                    else:
                        self.assertTrue(left>620 and bottom<315+115*(len(bounds)-3))
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_invalid_frame_and_false_reads(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(50,60)
        for change in (dict(kind='turn'),dict(view=1),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        geo,_=checks.geometry(r)
        for key in ('length','clearance','visible','pull','omega'):
            fake=deepcopy(geo)
            fake[key]+=.001
            with self.assertRaises(AssertionError):
                checks.validate(fake,geo)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=r['clock']/60,state=geo,tags=[],tones=[],pixels=[1080**2]+[0]*39,
                 safe=[1024*780]+[0]*39,**{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Orientation fiducial','Visible cord','Bear missing','Pivot or guide missing'}
                        <={q[1] for q in flags})
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
