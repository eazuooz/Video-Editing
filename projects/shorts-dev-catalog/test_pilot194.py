import unittest
from base64 import b64encode
import pilot194
import guide194 as guide
import bread194 as model
import checks194 as checks
import score194 as score


class Bread(unittest.TestCase):
    def test_sources(self):
        key,cfg,_,data=pilot194.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(data.splitlines()),len(score.poses()))
        self.assertFalse(cfg['gameplayIncluded'])

    def test_clock(self):
        self.assertEqual([score.pose(i,60)['clock'] for i in range(45,54)],[15,20,24,42,48,60,68,75,90])
        self.assertEqual([checks.expected(score.pose(i,60))['front'][0] for i in (36,37,38)],[270]*3)
        self.assertEqual(checks.expected(score.pose(52,60))['gaps'],[0]*5)

    def test_project(self):
        for row in score.poses():
            a=checks.expected(row)
            self.assertEqual(sum(checks.measure(a,row['view']).values()),240)
            self.assertTrue(all(20<=x<=360 for x in a['front']))
        self.assertEqual(checks.expected(score.pose(40,60))['front'][1],241)

    def test_tags(self):
        row=score.pose(5,60)
        with self.assertRaises(ValueError):checks.expected(dict(row,clock=33))
        t=dict(pose=row,frame=5,orientation=1,parcels=2,cx=0,cz=0,span=4.35,
               elevation=60,seconds=1,state=checks.expected(row),probe=b64encode(bytes(range(7,19))).decode())
        t.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for tag in list(range(3,22))+[24]:
            t['pixels'][tag]=t['safe'][tag]=3000
            y=650 if tag>=13 else 300
            t['top'][tag],t['bottom'][tag]=y,y+15
            x=round(539.5+(t['state']['front'][(tag-7)%6]-190)*1080/435)
            t['left'][tag]=x-23
            t['right'][tag]=x+23
        for tag,cm in checks.measure(t['state'],1).items():
            t['pixels'][tag]=t['safe'][tag]=round(cm*16*1080/435)
        t['pixels'][0]=1080**2-sum(t['pixels'])
        t['safe'][0]=1024*780-sum(t['safe'])
        self.assertFalse(checks.assess(row,5,t,model.report())[1])
        t['right'][7]-=18
        self.assertTrue(checks.assess(row,5,t,model.report())[1])

    def test_labels(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

