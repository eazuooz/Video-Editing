"""Read-only checks for the cabinet study. No frame generation."""
import json
from itertools import product
import math
from struct import pack,unpack
import unittest

import checks173 as checks
import guide173 as guide
import nook173 as model
import pilot173 as pilot
import score173 as score


def f32(value):
    return unpack('f',pack('f',value))[0]


class CabinetPilot(unittest.TestCase):
    def test_preflight_and_payload(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],297)
        self.assertEqual(len(set(score.KEYS)),72)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#마인크래프트'))
        packets=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([p['pose'] for p in packets],score.poses())
        for packet in packets:
            self.assertEqual(set(packet),{'pose','boxes','window','camera'})
            row=packet['pose']
            self.assertEqual(packet,score.payload(row))
            boxes,window=model.room(row['kind'],row['clock'])
            self.assertEqual(packet['boxes'],[x for b in boxes for x in b['lo']+b['hi']])
            self.assertEqual(packet['window'],window)

    def test_one_changed_variable(self):
        for i in (5,7,27,28,55):
            a,b=[score.expected(score.pose(i,t)) for t in (0,30)]
            self.assertEqual(a,b)
        for t in range(61):
            a=score.expected(score.pose(18,t))
            b=score.expected(score.pose(21,60-t))
            c=score.expected(score.pose(53,60-t))
            self.assertEqual(a,b)
            self.assertTrue(c['mask']==b['mask'] and c['metres']==a['metres'])
            self.assertEqual(a['full'],model.frame('lift',t)['full']['blocked'])
            self.assertIsNone(a['vertical'])
        self.assertEqual([score.expected(score.pose(18,t))['full'] for t in (0,30,60)],[16,14,10])
        self.assertEqual([score.expected(score.pose(23,t))['full'] for t in (0,10,30,60)],[16,14,6,4])
        self.assertEqual([score.expected(score.pose(25,t))['full'] for t in (29,30)],[16,24])
        self.assertEqual([score.expected(score.pose(31,t))['full'] for t in (29,30)],[16,460])

    def test_offscreen_hits(self):
        earlier=score.expected(score.pose(37,0))
        for t in range(61):
            p=score.expected(score.pose(37,t))
            for k in ('camera','boxes','probe','origin','ends','full','metres'):
                self.assertEqual(p[k],earlier[k])
            self.assertLess(p['window'][0],0)
            self.assertGreater(p['window'][1],0)
            self.assertEqual(p['inside'],16 if t<55 else 0)
        for i in (46,48,49):
            a,b=[score.expected(score.pose(i,t)) for t in (29,30)]
            self.assertEqual({sum(a['marks']),sum(b['marks'])},{0,16})
            self.assertEqual(a['mask'],b['mask'])
            self.assertEqual(a['metres'],b['metres'])
            self.assertEqual(a['window'],b['window'])
        self.assertEqual(score.expected(score.pose(44,0))['marks'],[])

    def test_float32_handoff(self):
        # Model the C# slab test independently at the precision of the native packet.
        seen=set()
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            key=(r['kind'],r['gap'],r['clock'],r['dense'])
            if key in seen:
                continue
            seen.add(key)
            e=score.expected(r)
            lo,hi,near,far=map(f32,e['window'])
            box=list(map(f32,e['boxes']))
            start=(f32((20-r['gap'])*f32(.001)),0.,0.)
            for j,d in enumerate(model.directions(16,64) if r['dense'] else model.RAYS):
                dx,dy,dz=d=tuple(map(f32,d))
                entry=1
                for k in range(0,len(box),6):
                    a,b=0,.5
                    for axis in range(3):
                        p,q=[f32(f32(box[k+h+axis]-start[axis])/d[axis]) for h in (0,3)]
                        a,b=max(a,min(p,q)),min(b,max(p,q))
                    if b>0 and a<=b:
                        entry=min(entry,a)
                x=f32(start[0]+f32(entry*dx))
                z=f32(entry*dz)
                self.assertEqual(e['mask'][j],0 if entry>.5 else 1 if lo<=x<hi and near<=z<far else 2)
                self.assertAlmostEqual(e['metres'][j],min(.5,entry),delta=.000003)

    def test_room_bounds_and_origin(self):
        for i,t in product(score.VIEWS,range(61)):
            p=score.pose(i,t)
            e=score.expected(p)
            camera=e['camera']
            right=704 if p['view'] in score.PLAN+score.METERS else 1052
            boxes=e['boxes']
            for k in range(0,len(boxes),6):
                for pt in product(*zip(boxes[k:k+3],boxes[k+3:k+6])):
                    x,y=score.project(camera,pt)
                    self.assertTrue(28<x<right and 150<y<930,(p,x,y))
                    self.assertGreater(math.hypot(x-84,y-864),51)
            x,y=e['probe']
            self.assertTrue(55<x<690 and 170<y<880)
            if p['view'] in score.DETAIL:
                self.assertEqual([x%1,y%1],[.5,.5])
                self.assertEqual(e['origin'],(0.,0.,0.))

    def test_guides_and_clearance(self):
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
                    else:
                        self.assertTrue(716<left<right<1025 and (410<top<bottom<592 or 712<top<bottom<840))
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_bad_pose_masks_and_inverted_display(self):
        row=score.pose(49,60)
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for fields in (dict(gap=0),dict(limited=True),dict(clock=42),dict(zoom=0)):
            with self.assertRaises(ValueError):
                score.expected(dict(row,**fields))
        e=score.expected(row)
        rec=dict(frame=0,pose=row,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=0,state=dict(e,overhead=True),chart=[0]*32,
                 floorHits=-1,pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(row,0,rec,model.report())
        self.assertTrue({'Missing floor','Wrong board','Orientation fiducial'}<={f[1] for f in flags})
        rec['state']['full']=0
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
