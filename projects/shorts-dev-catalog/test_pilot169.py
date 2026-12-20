"""Read-only CPU tests for the native fox study, including comparison-grid handoff."""
import json
import math
import unittest

import checks169 as checks
import fox169 as model
import guide169 as guide
import pilot169 as pilot
import score169 as score


class FoxPilot(unittest.TestCase):
    def test_sources_and_payload(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['count'],286)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertTrue(all(s['engine']=='Unity' and 'Unreal' in s['why'] for s in spec['experiments']))
        self.assertTrue(all(not s['confirmed'] for s in spec['gameCandidates'].values()))
        self.assertEqual(spec['title'].split(' #')[0],pilot.read(pilot.P/spec['candidateFile'])['title'])
        self.assertTrue(spec['title'].endswith('#포켓몬스터레드'))
        packets=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([r['pose'] for r in packets],score.poses())
        start=packets[0]
        self.assertEqual(len(start['points']),602*3)
        self.assertEqual(len(start['faces']),1152*5)
        self.assertEqual(start['faces'],[v for a,b,c,shade,part in model.FACES
                                       for v in (a,b,c,shade,int(part=='brush'))])
        for name,kind in (('four',0),('eight',2),('fine',3)):
            self.assertEqual(tuple(start[name]),score.pattern(kind))
        for packet in packets[1:]:
            r=packet['pose']
            if r['second']<0:
                self.assertEqual(list(packet),['pose'])
            else:
                self.assertEqual(tuple(packet['left']),score.pattern(r['kind'],r['clock']))
                self.assertEqual(tuple(packet['right']),score.pattern(r['second'],r['clock']))

    def test_palette_and_indices(self):
        tables=checks.TABLES
        self.assertEqual(len(set(tables)),13)
        self.assertEqual(len(set(tables[::4])),1)
        self.assertEqual(tuple(tables[:4]),model.COLOURS)
        for i in (16,22):
            a,b=[score.pose(i,t) for t in (29,30)]
            self.assertEqual(score.pattern(a['kind']),score.pattern(b['kind']))
            x,y=score.swatches(a),score.swatches(b)
            self.assertEqual([j for j in range(4) if x[j]!=y[j]],list(range(4)) if i==16 else [2])
        self.assertEqual(32**3,32768)
        self.assertEqual(score.expected(score.pose(17,30))['counts'][0][:4],[32,51,105,51])
        self.assertEqual(sum(score.expected(score.pose(25,30))['counts'][0]),239)

    def test_zoom_and_resample(self):
        a,b=score.pattern(6),score.pattern(3)
        self.assertEqual(len(a),64*48)
        self.assertEqual(a,tuple(score.pattern(2)[j//128*32+j%64//2] for j in range(3072)))
        self.assertEqual(sum(x!=y for x,y in zip(a,b)),256)
        self.assertEqual([score.pose(32,t)['kind'] for t in (29,30)],[6,3])
        self.assertEqual([sum(c) for c in score.expected(score.pose(35,60))['counts']],[956,969])

    def test_card_and_solid_angles(self):
        for v in (12,14,15):
            rows=[score.pose(i,t) for i in range(v*3,v*3+(6 if v!=14 else 3)) for t in range(61)]
            self.assertEqual(sorted(set(r['clock'] for r in rows)),list(range(121)))
        for i,expected in ((45,[969,969]),(47,[480,788]),(50,[0,477])):
            self.assertEqual([sum(c) for c in score.expected(score.pose(i,60))['counts']],expected)
        self.assertEqual(checks.fingerprint(4,0),checks.fingerprint(5,0))
        self.assertNotEqual(checks.fingerprint(4,120),checks.fingerprint(5,120))
        for t in range(121):
            self.assertEqual(score.pattern(5,t),tuple(model.frame('solid',t)['indices']))
        self.assertEqual(score.pose(40,57)['clock'],119)
        self.assertEqual(score.pose(40,60)['clock'],120)

    def test_wag_excluded_and_only_tip_changes(self):
        rows=[score.pose(52,t) for t in range(61)]
        self.assertEqual([r['opacity'] for r in rows[::30]],[100,62,25])
        self.assertTrue(all(r['clock']==r['wag']==0 and r['kind']==5 for r in rows))
        self.assertEqual({r['id'] for r in score.poses() if r['wag']},{56})
        tip={n for a,b,c,k,part in model.FACES if part=='brush' and k==7 for n in (a,b,c)}
        self.assertTrue(tip)
        # Only the tip uses the analytic stripe blend. No other body part reaches it in this view.
        self.assertLess(max(model.POINTS[j][0] for j in tip),-10)
        for j in range(61):
            u=j/60
            for x,y,z in model.POINTS:
                weight=min(1,max(0,(-x-4)/10.8))
                adjusted=y+1.5*math.sin(u*math.pi*2)*math.sin(u*math.pi)*weight**2
                a,b,_=model.project((x,adjusted,z),j)
                self.assertTrue(28<540+a*26<1052 and 150<490+(12-b)*26<810)

    def test_375px_labels(self):
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    key=(lang,guide.words(r,lang),tuple(guide.boards(r,lang)))
                    if key in seen:
                        continue
                    seen.add(key)
                    boxes=[]
                    for word,x,y,face,_ in guide.layout(r,lang):
                        a,b,c,d=face.getbbox(word)
                        left,top,right,bottom=x+a,y+b,x+c,y+d
                        self.assertTrue(28<=left<right<=1052 and 0<=top<bottom<=1080)
                        self.assertGreaterEqual(face.size*375/1080,12.8)
                        if len(boxes)<3:
                            self.assertTrue(bottom<150 or top>930)
                        else:
                            self.assertTrue(208<top<bottom<355 or 733<top<bottom<850)
                            self.assertTrue(right<521 or left>559)
                            self.assertTrue(bottom<813 or left>132)
                        for l,u,h,w in boxes:
                            self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                        boxes.append((left,top,right,bottom))

    def test_reject_fake_masks_or_invalid_pose(self):
        r=score.pose(14,60)
        rec=dict(pose=r,frame=0,parcels=1,orientation=1,cx=0,cz=0,elevation=90,span=1080,
                 seconds=0.,state=dict(scale=18,colour=list(model.COLOURS),quads=239,
                 triangles=0,shelf=checks.TABLES,deck=[],tail=0),stripes=[0,0],chips=[0]*16,
                 masks=['unverified'],pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('paint','left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Cell index mismatch','Cell coverage','Swatch RGB','Orientation fiducial'}<={f[1] for f in flags})
        for i,t in ((1,0),(57,0),(6,False),(5,5.5),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        for change in (dict(clock=60),dict(view=9),dict(kind=5),dict(green=True)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
