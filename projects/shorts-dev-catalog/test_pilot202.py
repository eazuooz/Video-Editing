import unittest
from base64 import b64encode
import pilot202
import guide202 as guide
import paw202 as model
import checks202 as checks
import score202 as score


class Paw(unittest.TestCase):
    def test_sources(self):
        key,cfg,_,data=pilot202.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(data.splitlines()),len(score.poses()))
        self.assertFalse(cfg['gameplayIncluded'])

    def test_clock(self):
        a=lambda k:checks.expected(score.pose(k,60))
        self.assertEqual([a(i)['reach']for i in (15,16,17)],[-1,0,40])
        self.assertEqual([a(i)['kind']for i in (27,28,29)],['dot','stripe','paw'])
        self.assertEqual([a(i)['solidRight']for i in range(48,51)],[1,0,0])
        self.assertEqual([a(i)['solidRight'] for i in (54,55,56)],[200,140,0])
        self.assertEqual(a(41)['angle'],15)
        self.assertEqual([a(i)['offset'] for i in (24,25,26)],[0,300,300])
        with self.assertRaises(ValueError):checks.expected(dict(score.pose(3,4),clock=121))

    def test_last_millimetre(self):
        y=lambda mm:540+(.47+mm*.0043)*1080/4.6
        centre=int(y(199.5))+.5
        self.assertLess(y(199),centre)
        self.assertLess(centre,y(200))
        for row in score.poses():
            a=score.expected(row)
            self.assertEqual(y(200-a['solidRight'])<centre, not a['through'])

    def test_sequence(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        h={f'{i:05}.png':i for i in range(len(rows))}
        t=[dict(orientation=-1,state=checks.expected(r),pixels=[0]*5+[20,10])for r in rows]
        flags=[]
        checks.comparisons(ids,t,h,flags)
        self.assertFalse(flags)
        h[f'{ids[15,60]:05}.png']=ids[16,60]
        checks.comparisons(ids,t,h,flags)
        self.assertTrue(flags)

    def test_masks(self):
        row=score.pose(5,60)
        t=dict(pose=row,frame=0,orientation=1,parcels=2,cx=0,cz=0,span=4.6,
               elevation=90,seconds=1,state=checks.expected(row),probe=b64encode(bytes([13,14,13,14])).decode())
        t.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for tag in (3,4,5,6,13,14,21,22):
            t['pixels'][tag]=t['safe'][tag]=1000
            t['top'][tag],t['bottom'][tag]=200,240
            x=210 if tag%2 else 800
            t['left'][tag],t['right'][tag]=x,x+25
        t['pixels'][0]=1080**2-sum(t['pixels'])
        t['safe'][0]=1024*780-sum(t['safe'])
        self.assertFalse(checks.assess(row,0,t,model.report())[1])
        t['probe']=b64encode(bytes([13,12,13,14])).decode()
        self.assertTrue(checks.assess(row,0,t,model.report())[1])

    def test_labels(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

