import unittest
from base64 import b64encode
from math import degrees
import pilot182
import guide182 as guide
import rain182 as rain
import checks182 as checks
import score182 as score


class Rain(unittest.TestCase):
    def test_source(self):
        key,cfg,_,poses=pilot182.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(poses.splitlines()),309)
        self.assertFalse(cfg['gameplayIncluded'])

    def test_arrivals(self):
        self.assertEqual([score.pose(i,60)['clock'] for i in (12,13,14)],[1,30,40])
        self.assertEqual([score.pose(i,60)['hits'] for i in (12,13,14)],[0,1,1])
        self.assertEqual(score.pose(17,60)['hits'],162)
        self.assertEqual([score.pose(i,60)['below'] for i in (47,50)],[20,0])
        states=[checks.expected(score.pose(i,60)) for i in (26,29,32,35,53)]
        self.assertTrue(all(s==states[0] for s in states))
        self.assertGreater(checks.expected(score.pose(40,60))['sparks'],0)

    def test_screen(self):
        coords=[(-3.2,2.37,-.58),(-.65,0,1.29),(.84,0,-2.76),(2.62,0,-2.15)]
        for seed in rain.emitters('scatter'):
            x,z,h,s=seed
            coords.extend([(x*.001,y,z*.001)for y in (0,h*.001+.00178*s)])
        for xyz in coords:
            x,y=checks.project(*xyz)
            self.assertTrue(32<x<1048 and 154<y<926,(xyz,x,y))

    def test_labels(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_masks(self):
        row=score.pose(5,60)
        with self.assertRaises(ValueError):checks.expected(dict(row,wet=True))
        trace=dict(pose=row,frame=5,orientation=1,parcels=1,cx=0,cz=-9,span=12.2,
                   elevation=degrees(checks.PITCH),seconds=1,state=checks.expected(row),
                   probe=b64encode(bytes([5,6])).decode())
        trace.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for tag in (5,6,10):
            trace['pixels'][tag]=trace['safe'][tag]=1200
            trace['top'][tag]=286
            trace['bottom'][tag]=345
            trace['left'][tag]=301
            trace['right'][tag]=340
        trace['pixels'][0]=1080**2-sum(trace['pixels'])
        trace['safe'][0]=1024*780-sum(trace['safe'])
        self.assertFalse(checks.assess(row,5,trace,rain.report())[1])
        trace['top'][10]=135
        self.assertTrue(checks.assess(row,5,trace,rain.report())[1])
