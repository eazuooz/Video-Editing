"""No capture. Exercise the strip packet and the readback checks with synthetic traces."""
from copy import deepcopy
import json
import unittest

import band204 as model
import checks204 as checks
import guide204 as guide
import pilot204 as pilot
import score204 as score


def sample(r,j):
    f=score.frame(r)
    e=checks.expected(r)
    tr=dict(pose=r,state=e,frame=j,span=1080,elevation=90,cx=0,cz=0,seconds=r['clock']/60,
            parcels=1,orientation=-1,cells=checks.samples(f) if not r['spread'] else [],
            pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,
            left=[40]*35,right=[1040]*35,top=[160]*35,bottom=[920]*35)
    p=tr['pixels']
    def dot(k,n,x,y):
        p[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    step=score.grid(r)[1]
    p[3]=3000
    if r['spread']:
        p[4:8]=[6900,15000,10000,5400]
        tr['left'][4:8]=[83,331,565,802]
        tr['right'][4:8]=[225,531,728,920]
    else:
        p[4:8]=[f['visible'][name]*step**2 for name in model.ORDER]
    if r['view'] in (4,5):
        p[15]=900
    else:
        p[8]=12400
        dot(9,1250,193 if step==22 else 84,423+78*f['index'])
        if f['contact']:
            p[11]=190
    def point(k,n,pos):
        dot(k,n,*score.project(r,0,pos[0]+.5,pos[1]+.5))
    if r['mark']==1:
        point(12,460,f['armEnd'])
        point(14,240,f['cuff'])
        p[13]=1860 if f['cuffError'] else 0
    if r['mark'] in (2,4):
        point(12,520,model.PROBES['shin'])
    if r['mark'] in (3,4):
        point(14,520,model.PROBES['chest'])
    if r['view']==15:
        p[16]=78450
        dot(18,860,709+60*r['hat'],286+52*r['coat'])
    if r['view'] in (16,17):
        p[16:18]=[n*(14 if r['view']==16 else 48)**2 for n in score.board(r)]
    p[1]=538000
    p[2]=1080**2-sum(p)
    tr['safe']=p[:]
    tr['safe'][1]-=1080**2-780*1024
    return tr


class TestPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.report=model.report()
        cls.trace=[sample(r,j) for j,r in enumerate(cls.rows)]

    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],230)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_score(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({r['run'] for r in self.rows},set(range(len(model.CASES))))
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            if i%3:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for i in score.SWITCHES:
            a,b=[score.pose(i,t) for t in (29,30)]
            self.assertEqual(score.frame(a)['index'],score.frame(b)['index'])
            self.assertNotEqual(a['art'],b['art'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),run=0))
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),art=[]))

    def test_packets(self):
        for r in self.rows:
            f=score.frame(r)
            it=iter(r['art'])
            for layer in f['layers']:
                code,index,option,n=next(it),next(it),next(it),next(it)
                self.assertEqual((model.ORDER[code-1],index,option),
                                 (layer['part'],layer['index'],layer['option']))
                pixels=[0]*1024
                for _ in range(n):
                    x,y,w,c=next(it),next(it),next(it),next(it)
                    offset=32*y+x
                    self.assertTrue(0<=x<x+w<=32 and 0<=y<32 and 0<c<2**24)
                    self.assertFalse(any(pixels[offset:offset+w]))
                    pixels[offset:offset+w]=[c]*w
                self.assertEqual(tuple(pixels),model.sprite(layer['part'],index,option))
            self.assertIsNone(next(it,None))

    def test_oblique_visibility(self):
        r=score.pose(14,60)
        strips=list(model.runs(score.frame(r)['layers']))
        for spread in range(101):
            row=dict(r,spread=spread)
            points=[[] for _ in range(4)]
            for d,x,y,w,c in strips:
                for u in (x,x+w):
                    for v in (y,y+1):
                        points[d].append(score.project(row,d,u,v))
            for d,plane in enumerate(points):
                plane.append(score.project(row,d,13,31.68))
                for x,y in plane:
                    self.assertTrue(38<=x<=1042 and 157<=y<=917)
                if spread==100 and d>0:
                    gap=min(p[0] for p in plane)-max(p[0] for p in points[d-1])
                    self.assertGreater(gap*375/1080,10)

    def test_guide_bounds(self):
        for lang in ('ko','en'):
            for i in score.CUES:
                for tick in range(61):
                    texts=guide.layout(score.pose(i,tick),lang)
                    self.assertEqual(len(texts),3)
                    for j,(text,x,y,face,color) in enumerate(texts):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        low,high=[(0,78),(78,150),(930,1080)][j]
                        self.assertTrue(low<=y+b<y+d<high,(i,text,y+b,y+d))

    def test_probes_and_counts(self):
        def row(i,t=60):
            return score.frame(score.pose(i,t))
        self.assertEqual([row(28,t)['cuffError'] for t in (29,30)],[9,0])
        self.assertEqual([row(i)['probes']['shin'] for i in (35,37)],['back','body'])
        self.assertEqual([row(i)['probes']['chest'] for i in (39,43)],['body','front'])
        self.assertEqual(model.compose(row(44)['layers'])[0][19*32+13],model.IVORY)
        self.assertEqual([score.board(score.pose(i,60)) for i in (47,48,50,52,53)],
                         [(50,0),(200,0),(200,104),(20,0),(20,8)])
        self.assertEqual([(row(i)['contact'],row(i)['strike']) for i in (7,8)],
                         [(False,False),(True,True)])

    def test_synthetic_validation(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            r=tr['pose']
            _,flags=checks.assess(r,j,tr,self.report)
            self.assertFalse(flags,(j,flags))
            hashes[f'{j:05}.png']=str((r['art'],r['spread'],r['mark'],score.board(r)))
        flags=[]
        results=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(results['swapHatAndCoatCells'],[52,131])
        self.assertEqual(results['obliqueViews'],26)
        hashes[f'{self.ids[28,60]:05}.png']=hashes[f'{self.ids[28,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([28,'Missing change'],flags)

    def test_broken_readbacks(self):
        for i,k,key in [(3,3,'top'),(8,9,'sumY'),(14,5,'left'),(24,12,'sumX'),
                        (38,12,'sumY'),(43,14,'sumY'),(47,18,'sumX'),(50,16,'left')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k in [(12,15),(26,13),(44,14),(47,16),(50,17),(53,16)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for key in ('safe','pixels'):
                tr[key][2]+=tr[key][k]
                tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[44,60]
        tr=deepcopy(self.trace[j])
        tr['cells'][24*32+10]^=1
        self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        tr['state']['order']=2134
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)

    def test_orientation_and_depth(self):
        src=(pilot.P/'Band204.cs.txt').read_text('utf8')
        shader=(pilot.P/'Band204.shader.txt').read_text('utf8')
        for token in ('UNITY_REVERSED_Z','_Pitch204.z*h','ZWrite On ZTest LEqual','tag/255.'):
            self.assertIn(token,shader)
        self.assertIn('new[]{1,-1}',src)
        self.assertIn('top.a==9 && bottom.b>250 && bottom.a==10',src)
        self.assertIn('Face(c+d,a,b,Ink(rgb,tag))',src)


if __name__=='__main__':
    unittest.main()
