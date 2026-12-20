from base64 import b64encode
from copy import deepcopy
import unittest

import checks170 as checks
import score170 as score
import pilot170
import guide170


class Counter(unittest.TestCase):
    def test_bundle(self):
        key,cfg,_,stream=pilot170.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(len(stream.splitlines()),cfg['count'])
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],382)

    def test_endpoints(self):
        def end(i):
            return score.expected(score.pose(i,60))
        self.assertEqual([end(n)['visible'] for n in [7,10,12,14,17,18,20,23,29,30,33,45,47]],
                         [1,2,3,4,128,127,255,0,256,0,255,255,0])
        self.assertEqual([end(n)['stamps'] for n in [41,42,43,44,45,47,49]],[0,1,2,0,1,256,0])
        self.assertEqual([end(n)['carry'] for n in [25,26,27,28]],[0,1,1,0])
        self.assertEqual([end(n)['reward'] for n in [52,53,54]],[0,1,1])

    def test_score(self):
        ids={(r['id'],r['tick'])for r in score.poses()}
        for i in range(3,57):
            self.assertIn((i,0),ids)
            self.assertIn((i,60),ids)
            for t in range(61):
                row=score.pose(i,t)
                if i not in (22,47) and t>0 and score.expected(row)!=score.expected(score.pose(i,t-1)):
                    self.assertIn((i,t-1),ids)
                    self.assertIn((i,t),ids)
                for lang in ('ko','en'):
                    for label,x,y,font,_ in guide170.layout(row,lang):
                        a,b,c,d=font.getbbox(label)
                        self.assertTrue(48<=x+a<x+c<=1032)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_corrupt_score(self):
        with self.assertRaises(ValueError):score.pose(57,22)
        with self.assertRaises(ValueError):score.pose(3,-1)
        with self.assertRaises(ValueError):score.expected(dict(score.pose(26,60),mode='award'))

    def test_bad_pixel_masks(self):
        row=score.pose(33,60)
        state=score.expected(row)
        counts=[0]*32
        for k in [3,4,5,*range(6,14),15,18]:counts[k]=5200
        counts[0]=1024*780-sum(counts)
        tr=dict(pose=row,frame=0,state=state,orientation=1,cx=0,cz=0,span=10.8,elevation=72,
                parcels=1,seconds=row['clock']/60,probe=b64encode(bytes(range(6,14))),
                left=[70]*32,right=[990]*32,top=[460]*32,bottom=[520]*32,
                safe=counts,pixels=[counts[0]+1080**2-1024*780]+counts[1:])
        audit=lambda r: checks.assess(row,0,r,score.model.report())[1]
        self.assertEqual(audit(tr),[])
        for name in ('top','left','probe','safe','bottom'):
            bad=deepcopy(tr)
            if name=='probe':bad[name]=b64encode(b'0'*8)
            elif name=='safe':
                bad[name][9]-=1
                bad[name][0]+=1
            else:bad[name][9]=12 if name!='bottom' else 586
            self.assertTrue(audit(bad))
        with self.assertRaises(AssertionError):audit(dict(tr,state=dict(state,visible=0)))
