"""CPU preflight for the one-sided courier and pinhole village."""
import json
from itertools import product
from struct import pack,unpack
import unittest

import checks181 as checks
import guide181 as guide
import turn181 as model
import pilot181 as pilot
import score181 as score


def f32(a):
    return unpack('f',pack('f',a))[0]


class PaperTown(unittest.TestCase):
    def test_pins_and_packets(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],305)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#돈스타브투게더'))
        packets=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([p['pose'] for p in packets],score.poses())
        self.assertEqual(packets[0]['atlas'],list(score.ATLAS))
        self.assertEqual(packets[0]['colours'],list(model.PALETTE))
        for j,packet in enumerate(packets):
            r=packet['pose']
            self.assertEqual(packet,score.payload(r,j==0))
            if j:
                self.assertEqual(set(packet),{'pose','drawing'})
            self.assertEqual(len(packet['drawing']),280)
            if r['view'] not in (10,11,12,13,14):
                self.assertEqual(packet['drawing'],score.ATLAS[score.FACES.index(score.expected(r)['face'])])

    def test_cue_clock_and_orbit_reversal(self):
        for i in score.VIEWS:
            a,b=score.pose(i,0),score.pose(i,60)
            if i%3!=2:
                self.assertEqual(score.expected(b),score.expected(score.pose(i+1,0)))
            for t in range(61):
                r=score.pose(i,t)
                self.assertLessEqual(abs(r['clock']-(a['clock']*(60-t)+b['clock']*t)/60),.5)
        self.assertEqual([score.pose(11,t)['clock'] for t in (29,30)],[59,60])
        self.assertEqual([score.pose(25,t)['clock'] for t in (29,30)],[29,30])
        for a,b in ((45,56),(46,55),(47,54)):
            for t in range(61):
                self.assertEqual(score.pose(a,t)['clock'],score.pose(b,60-t)['clock'])

    def test_depth_controls(self):
        for i,j,t in ((35,36,120),(39,42,75)):
            a,b=[score.expected(score.pose(k,60)) for k in (i,j)]
            self.assertTrue(a['tick']==b['tick']==t)
            for field in ('rows','anchor','corners','camera','support','screen'):
                self.assertEqual(a[field],b[field])
        self.assertEqual([score.expected(score.pose(i,60))['visible'] for i in (35,36,39,42)],
                         [137,0,67,135])
        self.assertEqual([score.raster(score.expected(score.pose(i,60))).count(11)
                          for i in (35,36,39,42)],[0,137,68,0])
        for r in score.poses():
            f=score.expected(r)
            seen=score.raster(f)
            if seen:
                self.assertEqual(len(seen),f['opaque'])
                self.assertEqual(sum(tag!=11 for tag in seen),f['visible'])
            else:
                self.assertTrue(f['width']<45 or not f['front'])

    def test_single_precision_slab_results(self):
        for r in score.poses():
            f=score.expected(r)
            box=f['pillar']
            if not box:
                continue
            eye=[f32(a) for a in f['camera']['eye']]
            hit=[]
            for n,digit in enumerate(''.join(f['rows'])):
                if digit=='.':
                    continue
                target=model.world(f['anchor'],f['right'],n%14+.5,n//14+.5)
                start,stop=0.,1.
                for p,q,a,b in zip(eye,target,box['lo'],box['hi']):
                    d=f32(f32(q)-p)
                    if d==0:
                        if not a<=p<=b:
                            stop=-1
                            break
                    else:
                        x,y=[f32(f32(f32(z)-p)/d) for z in (a,b)]
                        start=max(start,min(x,y))
                        stop=min(stop,max(x,y))
                if start<=stop and start<1 and stop>0:
                    hit.append(n)
            self.assertEqual(hit,f['blocked'])

    def test_projection_clearance_and_ground(self):
        for i,t in product(score.VIEWS,range(61)):
            r=score.pose(i,t)
            f=score.expected(r)
            for x,y,d in f['screen']:
                self.assertTrue(28<x<1052 and 150<y<930 and d>2)
                if r['view'] in (7,8,17):
                    self.assertLess(y,742)
                if y>709:
                    self.assertLess(x,808)
            if r['view']==10:
                self.assertAlmostEqual(f['support'][0],-1.72+.32*(f['tick']//20))
                self.assertEqual(f['support'][1:],[0.,0.])
            if r['view']==9:
                right=f['screen'][2][0]+38
                self.assertLess(right,800)
            if r['view']==13:
                self.assertLess(max(p[0] for p in f['screen']),812)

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
                        self.assertTrue(244<=left<right<824 and 881<=top<bottom<=930)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_reject_invalid_cues_masks_and_inversion(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(36,60)
        for change in (dict(kind='overlay'),dict(view=3),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        f=score.expected(r)
        centres=[]
        for j,digit in enumerate(''.join(f['rows'])):
            if digit!='.':
                point=model.world(f['anchor'],f['right'],j%14+.5,j//14+.5)
                centres.extend(model.project(f['camera'],point)[:2])
        state=dict(f,face=3,ink=137,eye=f['camera']['eye'],yaw=0,radius=5,boot=f['support'],
                   basePx=f['base'],corners=sum(f['screen'],[]),centres=centres)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=2,state=state,samples=[1]*137,ink=[0]*8,
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Missing foreground pillar','Orientation fiducial',
                         'Wrong colour or occlusion at a projected cell'}<={q[1] for q in flags})
        state['visible']=137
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
