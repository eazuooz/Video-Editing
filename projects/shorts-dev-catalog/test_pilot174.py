from base64 import b64encode
from copy import deepcopy
from math import radians,sin,cos
import unittest

import checks174 as checks
import score174 as score
import pilot174
import guide174


class Courier(unittest.TestCase):
    def test_bundle(self):
        key,cfg,_,stream=pilot174.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(stream.splitlines()),cfg['count'])
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],368)

    def test_endpoints(self):
        def last(i):
            return score.pose(i,60)
        self.assertEqual([last(i)['clock']for i in (33,34,35)],[60,60,108])
        self.assertEqual([last(i)['y']for i in (33,34,35)],[0,.96,0])
        self.assertTrue(all(last(i)['exit']for i in (5,14,23,47,53,56)))
        self.assertFalse(any(last(i)['exit']for i in (17,30,44)))
        self.assertTrue(all(last(i)['kick']for i in (3,4,40,51,52)))
        self.assertTrue(last(17)['blocked'])
        self.assertEqual(last(23)['height'],0)

    def test_anchors(self):
        ids={(r['id'],r['tick'])for r in score.poses()}
        self.assertTrue(set(score.KEYS)<=ids)
        for i in range(3,57):
            for t in range(61):
                row=score.pose(i,t)
                if t>0 and any(row.get(k)!=score.pose(i,t-1).get(k)
                               for k in ('exit','sliding','kick','pulse','blocked')):
                    self.assertIn((i,t-1),ids)
                    self.assertIn((i,t),ids)
                for lang in ('ko','en'):
                    for label,x,y,font,_ in guide174.layout(row,lang):
                        a,b,c,d=font.getbbox(label)
                        self.assertTrue(48<=x+a<x+c<=1032)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_forced_clock(self):
        with self.assertRaises(ValueError):score.pose(57,22)
        with self.assertRaises(ValueError):score.pose(3,-1)
        with self.assertRaises(ValueError):score.expected(dict(score.pose(26,60),y=5))

    def test_pixel_mismatch(self):
        row=score.pose(40,60)
        state=score.expected(row)
        counts=[0]*32
        for k in (2,3,4,5,6,7,9,10):counts[k]=3500
        counts[0]=1024*780-sum(counts)
        tr=dict(pose=row,frame=0,state=state,orientation=1,cx=2,cz=0,span=8.4,elevation=8,
                parcels=1,seconds=row['clock']/60,probe=b64encode(bytes([7,5])),
                left=[70]*32,right=[990]*32,top=[460]*32,bottom=[520]*32,
                safe=counts,pixels=[counts[0]+1080**2-1024*780]+counts[1:])
        x=round(539.5+(state['x']-2)*1080/8.4)
        y=round(539.5-((state['y']-1.8)*cos(radians(8))-.24*sin(radians(8)))*1080/8.4)
        tr['left'][7]=x-22
        tr['right'][7]=x+22
        tr['top'][7]=y-12
        tr['bottom'][7]=y+12
        audit=lambda r: checks.assess(row,0,r,score.model.report())[1]
        self.assertEqual(audit(tr),[])
        for name in ('top','left','probe','safe','bottom'):
            bad=deepcopy(tr)
            if name=='probe':bad[name]=b64encode(bytes([7,9]))
            elif name=='safe':
                bad[name][9]-=1
                bad[name][0]+=1
            elif name=='top':bad[name][9]=149
            elif name=='bottom':bad[name][7]+=14
            else:bad[name][7]-=26
            self.assertTrue(audit(bad))
        with self.assertRaises(AssertionError):audit(dict(tr,state=dict(state,launch=False)))
