import unittest
from base64 import b64encode
import pilot198
import guide198 as guide
import snow198 as model
import checks198 as checks
import score198 as score


class Snow(unittest.TestCase):
    def test_sources(self):
        key,cfg,_,data=pilot198.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(data.splitlines()),len(score.poses()))
        self.assertFalse(cfg['gameplayIncluded'])

    def test_clock(self):
        a=lambda k:checks.expected(score.pose(k,60))
        self.assertEqual([a(i)['depth'] for i in (12,13,14)],[0,0,80])
        self.assertEqual([a(i)['first'] for i in (45,46,47,50)],[34,0,0,0])
        self.assertEqual([a(i)['depth'] for i in range(51,57)],[80,40,20,1,0,0])
        self.assertEqual(a(50)['marked'],261)
        with self.assertRaises(ValueError):checks.expected(dict(score.pose(3,4),clock=121))

    def test_sequence(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        h={f'{i:05}.png':i for i in range(len(rows))}
        t=[dict(orientation=-1,state=checks.expected(r)) for r in rows]
        flags=[]
        checks.comparisons(ids,t,h,flags)
        self.assertFalse(flags)
        h[f'{ids[45,60]:05}.png']=ids[46,60]
        checks.comparisons(ids,t,h,flags)
        self.assertTrue(flags)

    def test_masks(self):
        row=score.pose(5,60)
        t=dict(pose=row,frame=0,orientation=1,parcels=2,cx=0,cz=0,span=4.6,
               elevation=68,seconds=1.5,state=checks.expected(row),probe=b64encode(bytes([12,13,8])).decode())
        t.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for tag in (1,2,5,6,7,8,12,13,14):
            t['pixels'][tag]=t['safe'][tag]=1000
            y={7:193,8:741,12:826}.get(tag,510)
            t['top'][tag],t['bottom'][tag]=y,y+33
            t['left'][tag],t['right'][tag]=558,588
        t['pixels'][0]=1080**2-sum(t['pixels'])
        t['safe'][0]=1024*780-sum(t['safe'])
        self.assertFalse(checks.assess(row,0,t,model.report())[1])
        t['top'][8]-=16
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

