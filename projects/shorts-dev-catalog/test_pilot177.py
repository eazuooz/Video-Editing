"""Read-only preflight, analytic projected masks, orientation and phone-safe annotation checks."""
import json
from itertools import product
import math
from struct import pack,unpack
import unittest

import checks177 as checks
import guide177 as guide
import pet177 as model
import pilot177 as pilot
import score177 as score


class DesktopPilot(unittest.TestCase):
    def test_handoff_and_sources(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],378)
        self.assertEqual(len(set(score.KEYS)),71)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#데스크톱구스'))
        packets=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([p['pose'] for p in packets],score.poses())
        for packet in packets:
            self.assertEqual(set(packet),{'pose','ellipses','path','offset','cameras'})
            row=packet['pose']
            self.assertEqual(packet,score.payload(row))
            self.assertEqual(len(packet['ellipses']),85)
            self.assertEqual(len(packet['path']),2*(row['clock']+1))
            self.assertEqual(packet['path'][-2:],packet['offset'])

    def test_logical_masks_and_layer_order(self):
        for r in score.poses():
            if r['point']=='none':
                self.assertEqual(len(checks.footprint(r['kind'],r['clock'])),64)
        self.assertEqual(checks.footprint('clear',60),checks.footprint('behind',60))
        self.assertNotEqual(checks.footprint('clear',100),checks.footprint('behind',100))
        for k in ('half','panel','bare','through'):
            self.assertEqual(checks.footprint('clear',100),checks.footprint(k,100))
        for i,t,n in ((5,20,1392),(5,60,0),(16,0,2835),(16,60,0),(17,60,2886),(54,60,2835)):
            self.assertEqual(score.expected(score.pose(i,t))['f']['visible'],n)

    def test_analytic_ellipsoid_support(self):
        # At integer sample centres, the shader's silhouette and the integer hit test agree.
        radii=set()
        for f in (model.frame('clear',j) for j in range(121)):
            radii.update((a,b) for _,_,a,b,_ in f['ellipses'])
        def f32(x):
            return unpack('f',pack('f',x))[0]
        for a,b in radii:
            self.assertLess(7*min(a,b)*.04,10)
            for x,y in product(range(-a-1,a+2),range(-b-1,b+2)):
                d=f32(f32(f32(x/a)**2)+f32(f32(y/b)**2))
                self.assertEqual(d<=f32(1.0000005),(x*b)**2+(y*a)**2<=(a*b)**2)

    def test_hit_gesture_and_path(self):
        results=[score.expected(score.pose(i,60)) for i in (20,22,23,25)]
        self.assertEqual([e['target'] for e in results],['pet','work','pet','work'])
        self.assertEqual([e['probe'] for e in results],[[395,111]]*2+[[360,144]]*2)
        self.assertTrue(all(e['f']['ellipses']==results[0]['f']['ellipses'] for e in results))
        for i,want in ((29,'left'),(30,'right'),(31,'left'),(32,'rest')):
            self.assertEqual(score.expected(score.pose(i,60))['f']['state']['gesture'],want)
        path=[r for r in score.poses() if 48<=r['id']<=49]
        self.assertEqual({r['clock'] for r in path},set(range(72,97)))
        self.assertEqual(score.expected(score.pose(49,60))['counts'],[22,1])
        for r in path:
            e=score.expected(r)
            self.assertEqual(len(e['pupils']),8)
            for j,gaze in enumerate(('raw','gaze')):
                dx,dy=e['f']['state'][gaze]
                self.assertEqual(e['pupils'][4*j:4*j+4],[
                    v for sign in (-1,1) for v in ((282.5+515*j)+6*(10*sign+3*dx),540.5+6*(-8+3*dy))])

    def test_body_and_pointer_safe_regions(self):
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            e=score.expected(r)
            f=e['f']
            for j,(cx,cy,k) in enumerate(score.lenses(r)):
                for dx,dy,a,b,_ in f['ellipses']:
                    self.assertTrue(28<cx+k*(dx-a)<cx+k*(dx+a)<1052)
                    self.assertTrue(150<cy+k*(dy-b)<cy+k*(dy+b)<930)
                    if k==6:
                        self.assertTrue(283<cy+k*(dy-b)<cy+k*(dy+b)<775)
                    if k==7 and i>=27:
                        self.assertLess(cx+k*(dx+a),720)
                if e['probe']:
                    x=cx+k*(e['probe'][0]-f['center'][0])
                    y=cy+k*(e['probe'][1]-f['center'][1])
                    self.assertTrue(65<x<1004 and 180<y<880)
                    if k>2:
                        for side in range(2):
                            q=4*j+2*side
                            self.assertGreater(math.dist([x,y],e['pupils'][q:q+2]),42)

    def test_phone_layout(self):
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
                    elif row['view'] in score.TWINS:
                        self.assertTrue(bottom<292 or top>760)
                        self.assertTrue(left>135 or bottom<811)
                    elif row['view'] in score.WIDE or i==26:
                        self.assertTrue(top>800 and left>135)
                    else:
                        self.assertTrue(left>720 and right<1014 and (bottom<306 or top>750))
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_wrong_state_and_inverted_screen(self):
        row=score.pose(14,60)
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for fields in (dict(kind='clear'),dict(point='fixed'),dict(clock=42),dict(view=0)):
            with self.assertRaises(ValueError):
                score.expected(dict(row,**fields))
        e=score.expected(row)
        f=e['f']
        state=dict(f['state'],target=e['target'],pupils=e['pupils'],counts=e['counts'],
                   point=e['probe'],center=f['center'],shells=17)
        rec=dict(frame=0,pose=row,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=row['clock']/60,state=state,visible=0,mask='',eyes=[],colours=[],
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(row,0,rec,model.report())
        self.assertTrue({'Logical pixel coverage','Pupil visibility','Orientation fiducial','Alpha controls'}<={f[1] for f in flags})
        state['target']='pet'
        with self.assertRaises(AssertionError):
            checks.assess(row,0,rec,model.report())
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),row)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),row)


if __name__=='__main__':
    unittest.main()
