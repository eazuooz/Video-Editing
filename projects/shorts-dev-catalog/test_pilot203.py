"""CPU preflight for two camera layers, shared states and 375 px guides."""
from copy import deepcopy
from itertools import product
import json
import unittest

import checks203 as checks
import guide203 as guide
import flip203 as model
import pilot203 as pilot
import score203 as score


def geo(i,t=60):
    return checks.geometry(score.pose(i,t))


def state(i,t=60):
    return geo(i,t)[0]


class Flip(unittest.TestCase):
    def test_prepare(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],352)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['source'],'C21')
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertEqual(len(spec['refmap']['C21']),6)
        self.assertTrue(spec['title'].endswith('#헤일로전쟁의서막애니버서리'))
        for r in spec['gameCandidates'].values():
            self.assertFalse(r['confirmed'])
            self.assertEqual(r['label'],'MOD')
        samples=[json.loads(row) for row in data.splitlines()]
        self.assertEqual([row['pose'] for row in samples],score.poses())
        self.assertTrue(all(set(row)=={'pose'} for row in samples[1:]))
        self.assertEqual(samples[0]['walls'],[n for rect in model.WALLS for n in rect])
        for i in score.SWITCH:
            self.assertNotEqual(geo(i,29),geo(i,30))

    def test_mod_disclosure(self):
        candidates=pilot.read(pilot.plan)['gameCandidates']
        for shot,lang in product(('G1','G2'),('ko','en')):
            text=candidates[shot]['onScreen'][lang]
            self.assertEqual(candidates[shot]['overlay'],'every-frame')
            self.assertEqual(list(guide.titles(shot,lang)),text)
            self.assertIn('MOD',text[0])
            bottom=0
            for label,x,y,face,_ in guide.game_layout(shot,lang):
                a,b,c,d=face.getbbox(label)
                self.assertTrue(28<=x+a<x+c<=1052)
                self.assertTrue(bottom<=y+b<y+d<150)
                self.assertGreaterEqual(face.size*375/1080,12.8)
                bottom=y+d
        self.assertIn('본편',guide.game_titles('G1')[1])
        with self.assertRaises(ValueError):
            guide.game_titles('G3')

    def test_drift_and_shared(self):
        for t in range(61):
            self.assertEqual(state(10,t)['solid'],state(10,0)['solid'])
            self.assertEqual(state(10,t)['sources'][2:],state(10,0)['sources'][2:])
        self.assertEqual(state(11)['pixel']['step']-state(11)['solid']['step'],30)
        self.assertEqual(state(12)['pixel']['hp'],2)
        self.assertFalse(state(12)['pixel']['latched'])
        self.assertTrue(state(13)['pixel']['latched'])
        self.assertEqual(state(13)['pixel']['door'],0)
        self.assertEqual(state(14)['pixel']['door'],1800)
        self.assertEqual(state(14)['solid']['door'],0)
        self.assertEqual(state(19,29)['shown'],state(37,29)['shown'])
        self.assertEqual([state(19,t)['shown']['x'] for t in (29,30)],[870,0])
        self.assertEqual([state(37,t)['shown']['x'] for t in (29,30)],[870,900])
        self.assertEqual(state(19,30)['shown']['hp'],3)
        self.assertEqual(state(37,30)['shown']['hp'],2)
        self.assertEqual(state(19,30)['shown']['door'],0)
        self.assertEqual(state(37,30)['shown']['door'],1800)
        self.assertEqual(state(37,30)['shown'],model.report()['cut'][1])
        self.assertEqual(state(35,29)['split'],True)
        self.assertEqual(state(35,30)['split'],False)
        self.assertEqual(state(35,29)['pixel'],state(35,30)['pixel'])

    def test_same_ray_and_stepped_fade(self):
        self.assertEqual(geo(40,29)[2][0],0xf0a030)
        self.assertEqual(geo(40,30)[2][0],0x30d0e0)
        self.assertEqual(state(40,30)['sources'],state(40,29)['sources'])
        for t in range(61):
            g,tags,tones=geo(43,t)
            self.assertEqual(g['pixel'],state(42)['pixel'])
            self.assertEqual(g['weight60'],(t+1)//2)
            self.assertEqual(tags[-3:],[21,22,23])
            self.assertEqual(tones[-2],tones[0])
            self.assertEqual(tones[0],checks.rgb(model.mix(*model.ROOF,g['weight60'])))
        points=((45,0),(45,60),(46,60),(47,30),(47,60))
        for (i,k),expected in zip(points,model.report()['fade'],strict=True):
            frame,_,tones=geo(i,k)
            self.assertEqual(frame['shown']['step'],expected['tick'])
            self.assertEqual(frame['weight60'],expected['weight60'])
            self.assertEqual(tones[0],checks.rgb(expected['rgb']))
            self.assertEqual(tones[0],tones[-2])
        self.assertEqual(geo(44),geo(46))
        self.assertEqual(geo(46),geo(49))
        self.assertEqual(geo(47),geo(50))
        self.assertEqual(geo(50)[2][0],0x30d0e0)
        self.assertIn('241 / 241',guide.words(score.pose(53,60),'ko')[-1])

    def test_geometry(self):
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            g,tags,tones=geo(i,t)
            self.assertEqual(len(g['sources']),4)
            self.assertEqual(len(g['probes']),2*len(tags))
            self.assertEqual(len(tags),len(tones))
            for j in (0,1):
                c=score.camera(r,j)
                x,y=g['sources'][2*j:2*j+2]
                a,b,h,w=c['bounds']
                self.assertTrue(a+280*c['scale']<x<h-280*c['scale'])
                self.assertTrue(b+280*c['scale']<y<w-280*c['scale'])
                self.assertAlmostEqual(c['cosine']**2+c['sine']**2,1.)
            if r['view'] not in (3,4,5,6):
                self.assertEqual(g['pixel'],g['solid'])
            if 0<g['weight60']<60:
                self.assertEqual(g['tilt'],0.)
                self.assertEqual(g['sources'][:2],g['sources'][2:])
            for tag,x,y in zip(tags,g['probes'][::2],g['probes'][1::2]):
                self.assertTrue(48<x<1032 and 165<y<905)
                if tag in (4,6):
                    a,b,h,w=score.camera(r,1 if x>=540 else 0)['bounds']
                    self.assertTrue(a+5<x<h-5 and b+5<y<w-5,(i,t,tag,x,y))
        self.assertGreater(state(32,0)['sources'][3]-state(32,60)['sources'][3],70)

    def test_phone_labels(self):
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
                    else:
                        self.assertTrue(150<top<bottom<930)
                        self.assertTrue(bottom<252 or top>803)
                        self.assertTrue(bottom<800 or left>127)
                        _,tags,_=geo(i,t)
                        pts=state(i,t)['probes']
                        for tag,u,v in zip(tags,pts[::2],pts[1::2]):
                            margin=29 if tag in (21,22,23) else 20
                            self.assertTrue(u+margin<left or u-margin>right or v+margin<top or v-margin>bottom)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_invalid_frame_and_false_reads(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(46,60)
        for change in (dict(view=1),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        with self.assertRaises(ValueError):
            score.camera(r,2)
        g,tags,tones=checks.geometry(r)
        checks.validate(deepcopy(g),g)
        for key in ('x','z','step','door','hp','latched'):
            fake=deepcopy(g)
            fake['solid'][key]+=1
            with self.assertRaises(AssertionError):
                checks.validate(fake,g)
        fake=deepcopy(g)
        fake['sources'][0]+=1
        with self.assertRaises(AssertionError):
            checks.validate(fake,g)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=r['clock']/60,state=g,tags=[0]*len(tags),tones=[0]*len(tones),sources=[0,0],
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Orientation fiducial','Colour readback','Hidden roof, door or gauge',
                         'Missing roof','Missing maze','Channel swatches','Unreadable gauges'}
                        <={q[1] for q in flags})
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
