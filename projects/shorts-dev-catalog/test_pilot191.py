"""Preflight the greenhouse inputs, causal order and visibility checks. CPU only."""
from copy import deepcopy
from itertools import product
import json
import unittest

import checks191 as checks
import green191 as model
import guide191 as guide
import pilot191 as pilot
import score191 as score


def stages(i,t=60):
    return checks.geometry(score.pose(i,t))['stages']


class GreenhousePilot(unittest.TestCase):
    def test_contract(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],336)
        self.assertEqual(len(set(score.KEYS)),70)
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual((cfg['source'],cfg['additionalSources']),('A57',['C50']))
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertEqual(set(spec['refmap']),{'A57','C50'})
        self.assertTrue(spec['title'].endswith('#노이타'))
        self.assertFalse(any(row['confirmed'] for row in spec['gameCandidates'].values()))
        packet=[json.loads(line) for line in data.splitlines()]
        self.assertEqual([d['pose'] for d in packet],score.poses())
        for d in packet:
            self.assertEqual(set(d),{'pose','inputs'})
            self.assertEqual(len(d['inputs']),len(score.expected(d['pose'])))
            for setup in d['inputs']:
                self.assertEqual(set(setup),{'source','wood','wet','pulse','lamp'})

    def test_order_and_single_variables(self):
        self.assertEqual(stages(10)[0]['events'],['contact'])
        self.assertFalse(stages(11)[0]['lit'])
        self.assertTrue(stages(14)[0]['wet'])
        for i,key in ((8,'pulse'),(16,'wood'),(19,'wet'),(29,'lamp'),(38,'source'),
                      (41,'source'),(44,'lamp'),(50,'pulse')):
            a,b=score.payload(score.pose(i,60))['inputs']
            self.assertEqual([k for k in a if a[k]!=b[k]],[key])
        self.assertEqual(stages(21,0),stages(51))
        self.assertEqual(stages(25),stages(30,0))
        self.assertEqual(stages(53),stages(54,0))
        self.assertEqual(stages(55),stages(56))
        self.assertEqual(stages(47),[])
        self.assertEqual([checks.geometry(score.pose(47,t))['flash'] for t in (29,30)],[0,1])

    def test_trigger_edges(self):
        self.assertEqual(stages(25)[0]['dose'],1)
        self.assertEqual(stages(25)[0]['high'],1225)
        self.assertEqual([s['dose'] for s in stages(29,29)],[29,29])
        self.assertEqual([s['dose'] for s in stages(29,30)],[29,30])
        self.assertEqual([s['drop'] for s in stages(29,30)],[-1,1225])
        self.assertEqual(stages(31)[0]['events'],['melt'])
        self.assertEqual(stages(34,29)[0]['drop'],80)
        self.assertEqual(stages(34,30)[0]['events'],['land','quench'])
        self.assertEqual([s['lit'] for s in stages(38)],[False,True])
        self.assertEqual([s['wet'] for s in stages(44)],[False,True])
        self.assertEqual([s['lit'] for s in stages(49,30)],[True,False])
        self.assertEqual([s['events'] for s in stages(50,30)],[['land','quench'],['land','blocked']])
        self.assertEqual(stages(54)[0]['high'],1225)
        self.assertEqual(stages(55)[0]['high'],-1)

    def test_coverage_and_clock(self):
        cases=set()
        for i,t in product(score.VIEWS,range(61)):
            row=score.pose(i,t)
            geo=checks.geometry(row)
            cases.update(r['case'] for r in score.expected(row))
            self.assertEqual(2*len(geo['tags']),len(geo['probes']))
            for x,y in zip(geo['probes'][::2],geo['probes'][1::2]):
                self.assertTrue(30<x<1050 and 254<y<903)
            for j,s in enumerate(geo['stages']):
                bounds=[score.project(s['camera'],x,h,z)
                        for x,h,z in product((-660,660),(-268,1610),(-230,280))]
                for x,y in bounds:
                    self.assertTrue(28<=x<=1052 and 150<=y<=930)
                    if row['right']:
                        self.assertTrue(y>=245 and (x>552 if j else x<528))
                if s['drop']!=-1:
                    a=score.project(s['camera'],0,s['drop'])
                    b=score.project(s['camera'],0,s['top'])
                    self.assertGreater(b[1]-a[1],24)
                if s['dose']==30:
                    self.assertEqual(s['source'],'empty')
        self.assertEqual(cases,set(model.CASES))

    def test_matched_release(self):
        for i,t in product((39,40,41),range(61)):
            a,b=stages(i,t)
            for k in ('lit','wet','low','high','drop','bottom','top','pulse'):
                self.assertEqual(a[k],b[k])
        self.assertEqual([s['events'] for s in stages(40)],[['melt'],['pour']])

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
                    else:
                        self.assertTrue(166<=top<bottom<=241 and left>62 and right<1020)
                    for l,u,h,w in bounds:
                        self.assertTrue(h<=left or l>=right or w<=top or u>=bottom)
                    bounds.append((left,top,right,bottom))

    def test_invalid_inputs_and_visibility(self):
        for i,t in ((1,0),(57,0),(18,False),(5,4.1),(5,-1),(53,61)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        r=score.pose(29,60)
        for change in (dict(left='lamp'),dict(view=1),dict(clock=42)):
            with self.assertRaises(ValueError):
                score.expected(dict(r,**change))
        geo=checks.geometry(r)
        for key in ('drop','high','top','dose'):
            fake=deepcopy(geo)
            fake['stages'][1][key]+=1
            with self.assertRaises(AssertionError):
                checks.validate(fake,geo)
        rec=dict(frame=0,pose=r,orientation=1,parcels=1,cx=0,cz=0,span=1080,elevation=90,
                 seconds=r['clock']/60,state=geo,tags=[],tones=[],pixels=[1080**2]+[0]*39,
                 safe=[1024*780]+[0]*39,**{k:[0]*40 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(r,0,rec,model.report())
        self.assertTrue({'Wrong surface','Orientation fiducial','Wrong surface colour',
                         'Meter disagrees with dose'}<={q[1] for q in flags})
        class Pixel:
            def getpixel(self,xy):
                return (255,135,70) if xy[1]>500 else (91,216,240)
        guide.orientation(Pixel(),r)
        with self.assertRaises(ValueError):
            guide.orientation(type('Flip',(),{'getpixel':lambda _,xy:Pixel().getpixel((0,1080-xy[1]))})(),r)


if __name__=='__main__':
    unittest.main()
