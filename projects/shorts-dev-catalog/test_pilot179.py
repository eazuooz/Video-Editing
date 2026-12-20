"""Data, phone layout and synthetic readback tests. No editor or capture."""
from copy import deepcopy
import json
import unittest

import checks179 as checks
import guide179 as guide
import net179 as model
import pilot179 as pilot
import score179 as score


def sample(row,i):
    s=score.expected(row)
    tr=dict(frame=i,pose=row,state=s,parcels=1,orientation=-1,cx=0,cz=0,span=1080/660,
            elevation=90,seconds=row['clock']/60,pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,
            left=[42]*35,top=[179]*35,right=[1043]*35,bottom=[920]*35)
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    def add_ball(state,second):
        k=25 if second else 9
        x,y=score.project(row,state['ball'],second)
        pix[k-1]=10900
        dot(k,254,x,y)
        dot(k+1,820,x+(7 if state['velocity'][2]>0 else -7),y-.115*score.camera(row,second)[2]-35)
    pix[2:8]=[3600,6800,2700,11500,4400,4800]
    if row['show']:
        add_ball(s,False)
    if row['mode']==score.SPLIT:
        tr['second']=score.expected(row,True)
        add_ball(tr['second'],True)
        pix[27]=2500
    elif row['mode']==score.BUILD:
        if row['stage']<2:
            pix[5:7]=[0,0]
        if row['stage']<5:
            pix[7]=0
    elif row['mode']==score.CLOTH and row['stage']>=1:
        pix[11]=146000
        if row['stage']==2:
            pix[5:8]=[0,0,0]
    elif row['mode']==score.TUG:
        pix[12]=1110
        for k in (13,14):
            j=3*(k+1)
            dot(k,605,*score.project(row,s['points'][j:j+3]))
    a,b,c=checks.bars(row,s)
    pix[16],pix[18],pix[19]=a*22,b*22,c*36
    if 12<=row['view']<=17:
        pix[20:23]=[38000,5100,len(s['cuts'])*416]
    pix[1]=1080**2-sum(pix)
    tr['safe']=pix[:]
    tr['safe'][1]-=1080**2-1024*780
    return tr


class TestNetPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.trace=[sample(r,j) for j,r in enumerate(cls.rows)]
        cls.report=model.report()

    def test_read_only_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],230)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_schedule(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({r['stage'] for r in self.rows if r['mode']==score.TUG},set(range(-1,6)))
        self.assertEqual({r['shot'] for r in self.rows if r['trial']==1},{1,2,3,4})
        for i in score.CUES:
            samples=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(samples,sorted(samples))
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(43,60),shot=2))
        self.assertRaises(ValueError,score.frame,score.pose(43,60),True)

    def test_guide_width(self):
        for lang in ('ko','en'):
            for text,x,y,face,cy in guide.split_labels(lang):
                l,a,h,b=face.getbbox(text)
                self.assertTrue(52<x+l<x+h<260 and cy-37<y+a<y+b<cy+37)
            for i in score.CUES:
                for tick in range(61):
                    for text,x,y,face,color in guide.layout(score.pose(i,tick),lang):
                        l,a,h,b=face.getbbox(text)
                        self.assertTrue(52<=x+l<x+h<=1028,text)
                        self.assertTrue(0<=y+a<y+b<=150 or 930<=y+a<y+b<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)

    def test_projection_and_frame_safety(self):
        for r in self.rows:
            for second in ([False,True] if r['mode']==score.SPLIT else [False]):
                f=score.frame(r,second)
                for p in f['points']:
                    x,y=score.project(r,p,second)
                    self.assertTrue(50<x<1030 and 170<y<910)
                if r['show']:
                    x,y=score.project(r,f['ball'],second)
                    rad=score.camera(r,second)[2]*.115
                    self.assertTrue(28<x-rad<x+rad<1052 and 150<y-rad-52<y+rad<930)
                    if r['mode']==score.SPLIT:
                        self.assertGreater(x-rad,260)
        for actual,nominal in zip(score.project(score.pose(14,60),model.REST[0]),(243,213)):
            self.assertAlmostEqual(actual,nominal)

    def test_individual_evidence(self):
        a=score.expected(score.pose(19,60))
        b=score.expected(score.pose(23,60))
        self.assertAlmostEqual(a['length'],.18)
        self.assertAlmostEqual(b['length'],.24)
        self.assertAlmostEqual(a['points'][42]-b['points'][42],.06)
        self.assertEqual(score.frame(score.pose(16,60))['points'],model.frame('fresh',9)['points'])
        delayed=score.frame(score.pose(43,30))
        self.assertFalse(delayed['broken'])
        self.assertLess(delayed['velocity'][2],0)
        self.assertEqual(len(score.frame(score.pose(43,60))['broken']),4)
        self.assertEqual(score.frame(score.pose(47,20))['clearStep'],23)
        q=score.pose(56,60)
        self.assertGreater(score.frame(q)['velocity'][2],0)
        self.assertLess(score.frame(q,True)['velocity'][2],0)

    def test_trace_and_comparisons(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            q=tr['pose']
            _,issues=checks.assess(q,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((q['clock'],q['stage'],q['angle'],q['shot']))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['rulerWidths'],[432,576,497,491,490])
        self.assertEqual(result['depthBars'],[347,497])
        self.assertEqual(result['brokenCounts'],[0,0,4,4,0])
        self.assertEqual(result['clearStep'],23)
        hashes[f'{self.ids[43,60]:05}.png']=hashes[f'{self.ids[43,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([43,'Missing change'],flags)

    def test_reject_corrupt_trace(self):
        for i,k in [(10,4),(12,5),(14,7),(16,11),(23,16),(26,13),(32,18),(41,19),
                    (43,22),(47,9),(53,10),(56,25),(56,27)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k,key in [(25,13,'sumX'),(43,9,'sumY'),(56,3,'top')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        for key in ('points','ball','wear','velocity'):
            j=self.ids[56,60]
            tr=deepcopy(self.trace[j])
            tr['second'][key][0]+=.001
            self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)


if __name__=='__main__':
    unittest.main()
