import unittest
from base64 import b64encode
from copy import deepcopy
from math import sin,cos,radians
import guide178
import score178 as score
import checks178 as checks
import pilot178


class Delivery(unittest.TestCase):
    def test_inputs(self):
        key,cfg,_,poses=pilot178.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(poses.splitlines()),393)
        self.assertEqual(cfg['count'],393)
        self.assertFalse(cfg['gameplayIncluded'])

    def test_contact(self):
        for i in (3,42,45,48,54):
            self.assertEqual(score.expected(score.pose(i,0))['slide'],0)
            r=score.pose(i+2,60)
            self.assertEqual(score.expected(r)['slide'],120)
            self.assertEqual(r['left']['hip'],r['right']['hip'])
        self.assertEqual(score.expected(score.pose(27,60))['offset'],72)
        self.assertEqual(score.expected(score.pose(28,60))['offset'],0)

    def test_directions(self):
        self.assertEqual([score.pose(i,60)['right']['choice'] for i in (24,25,26)],
                         ['east','east','west'])
        self.assertEqual({score.pose(i,60)['left']['choice'] for i in (24,25,26)},{'pause'})

    def test_coverage(self):
        rows=score.poses()
        marked={(r['id'],r['tick']) for r in rows}
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for side,base in [('left',270),('right',810)]:
                    j=r[side]
                    x=base+j['wristX']*1.08/5.2
                    y=540-((j['wristY']*.001-1.03)*cos(radians(12))-.341*sin(radians(12)))*1080/5.2
                    self.assertTrue(51<x<1029 and 175<y<905)
                if t in (0,60)or r['right']['choice']!=score.pose(i,t-1)['right']['choice']:
                    self.assertIn((i,t),marked)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide178.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_error_detection(self):
        row=score.pose(5,60)
        bad=deepcopy(row)
        bad['right']['toe']+=120
        with self.assertRaises(ValueError):checks.expected(bad)
        trace=dict(pose=row,frame=5,orientation=-1,parcels=2,cx=0,cz=0,span=5.2,
                   elevation=12,seconds=1,state=checks.expected(row),probe=b64encode(bytes([6,7,8,9])).decode())
        trace.update({key:[0]*32 for key in ('pixels','safe','left','right','top','bottom')})
        for j,key in enumerate(('left','right')):
            for tag in range(4+j,16,2):
                trace['pixels'][tag]=trace['safe'][tag]=8000
                trace['top'][tag]=212
                trace['bottom'][tag]=500
                mm={6:row[key]['toe']+39,8:row[key]['hip'],10:row[key]['wristX']}.get(tag-j,0)
                x=round(269.5+j*540+mm*1.08/5.2)
                trace['left'][tag]=x-16
                trace['right'][tag]=x+16
        trace['pixels'][0]=1080**2-sum(trace['pixels'])
        trace['safe'][0]=1024*780-sum(trace['safe'])
        report={'ankleShiftMm':[120,0]}
        self.assertFalse(checks.assess(row,5,trace,report)[1])
        trace['left'][7]+=20
        self.assertTrue(checks.assess(row,5,trace,report)[1])
