"""CPU preflight for the original arch. Does not stage, render or open a game."""
from copy import deepcopy
from itertools import product
import json
import math
import unittest

import arch187 as model
import checks187 as checks
import guide187 as guide
import pilot187 as pilot
import score187 as score


def geo(i,t=60):
    return checks.geometry(score.pose(i,t))


class FestivalArch(unittest.TestCase):
    def test_inputs_and_data(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],335)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertEqual((cfg['source'],cfg['additionalSources']),('A20',['B72']))
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertEqual(set(spec['refmap']),{'A20','B72'})
        self.assertFalse(any(r['confirmed'] for r in spec['gameCandidates'].values()))
        self.assertTrue(spec['title'].endswith('#티어다운'))
        packet=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([p['pose'] for p in packet],score.poses())
        self.assertTrue(all(set(p)=={'pose'} for p in packet[1:]))
        p=packet[0]
        self.assertEqual(len(p['cells']),88)
        self.assertEqual(len(p['outline']),32)
        self.assertEqual(p['links'],[q for pair in model.MIDPOINTS for q in pair])
        self.assertEqual(p['grades'],list(model.GRADES))

    def test_swap_dust_and_triggers(self):
        a,b=[geo(7,t)['actors'][0] for t in (29,30)]
        self.assertEqual([a['sideFaces'],b['sideFaces']],[16,44])
        self.assertEqual([a['pieces'],b['pieces']],[1,11])
        self.assertEqual(a['centres'],b['centres'])
        self.assertNotEqual(geo(8)['actors'][0]['centres'],a['centres'])
        self.assertEqual(geo(14)['actors'][0]['cut'],[])
        self.assertAlmostEqual(geo(14)['actors'][0]['marks'][1],.18)
        self.assertEqual(geo(16)['actors'][0]['dust'],[5])
        self.assertEqual(geo(17,5)['actors'][0]['dust'],[])
        for i in (11,20,23):
            a,b=geo(i)['actors']
            self.assertEqual(a['marks']==b['marks'],i==23)
            self.assertEqual(a['shifts']==b['shifts'],i==11)
        self.assertEqual([a['cut'] for a in geo(20)['actors']],[[0,1],[8,9]])
        self.assertEqual([a['cut'] for a in geo(23)['actors']],[[],[2,3]])

    def test_local_subdivision_and_reset(self):
        before,after=geo(30,29),geo(30,30)
        self.assertEqual((before['parts'],before['tests']),(2,2))
        self.assertEqual((after['parts'],after['tests']),(5,20))
        self.assertAlmostEqual(sum(before['areas']),sum(after['areas']))
        self.assertEqual([score.pose(35,t)['host'] for t in (29,30)],[1,9])
        for j in (34,35,38):
            row=geo(j)
            self.assertEqual((row['unchanged'],row['parts']),(10,15))
            self.assertEqual(row['actors'][0]['pieces'],15)
            self.assertEqual(row['actors'][0]['sideFaces'],64)
            hosts=score.pose(j,60)['host']
            for a,b in zip(row['areas'],after['areas']):
                self.assertAlmostEqual(a,b)
            self.assertAlmostEqual(sum(row['areas']),model.area(model.CELLS[hosts]))
        self.assertEqual(geo(39)['parts'],11)
        self.assertEqual(geo(39)['actors'][0]['cut'],[])

    def test_support_path(self):
        self.assertEqual(geo(44),geo(47))
        self.assertEqual(geo(43),geo(55,30))
        before,after=[geo(49,t)['actors'][0] for t in (29,30)]
        self.assertEqual(before['roots'].count(-1),10)
        self.assertEqual(after['roots'],[-1,1]+[2]*7+[9,-1])
        self.assertEqual(before['centres'],after['centres'])
        self.assertEqual(after['links'],6)
        a,b=geo(53)['actors']
        self.assertEqual(a['links'],8)
        self.assertEqual(a['roots'],before['roots'])
        self.assertEqual(b['roots'],after['roots'])
        for k in range(2,9):
            self.assertEqual(b['shifts'][3*k:3*k+3],b['shifts'][6:9])
            self.assertGreater(b['centres'][2*k+1],a['centres'][2*k+1]+100)
        self.assertEqual(geo(50),geo(56))

    def test_projection_clearance(self):
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            for j,e in enumerate(score.expected(row)['actors']):
                cam=e['camera']
                for cell,shift in zip(model.CELLS,e['shift']):
                    for (x,y),z in product(cell,(0,model.DEPTH)):
                        u,v=score.project(cam,x,y+shift[1],z+shift[2])
                        self.assertTrue(32<u<1048 and 158<v<925,(row,u,v))
                        if row['view'] in score.DUAL:
                            self.assertTrue(v>275 and (u>555 if j else u<525))
                        if row['view']==4:
                            self.assertLess(u,705)
                        if row['view'] in (11,12):
                            self.assertLess(u,546)
        for i in (29,32,35):
            row=score.pose(i,60)
            xy=checks.geometry(row)['localSites']
            xy=list(zip(xy[::2],xy[1::2]))
            self.assertTrue(all(130<x<1030 and 345<y<775 for x,y in xy))
            self.assertGreater(min(math.dist(a,b) for a,b in product(xy,repeat=2) if a!=b),90)

    def test_phone_guides(self):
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
                    elif row['view']==4:
                        self.assertTrue(270<top<bottom<361 and left>712)
                    elif row['view'] in (11,12):
                        self.assertTrue(210<top<bottom<333 and left>575)
                    else:
                        self.assertTrue(201<=top<bottom<=275)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_false_readback_and_bad_input(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(38,60)
        for change in (dict(kind='left'),dict(view=1),dict(clock=42),dict(host=1),dict(points=2)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        state=geo(38)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=0,state=state,dots=[],colour=[],colourTag=[],
                 pixels=[1080**2]+[0]*39,safe=[1024*780]+[0]*39,
                 **{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Wrong points','Orientation fiducial','Partition edges missing',
                         'Wrong palette','Panel replacement'}<={q[1] for q in flags})
        for k in ('roots','shifts','centres','cut'):
            fake=deepcopy(geo(56))
            fake['actors'][0][k][0]+=1
            with self.assertRaises(AssertionError):
                checks.validate(fake,geo(56))
        state['areas'][2]+=.1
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
