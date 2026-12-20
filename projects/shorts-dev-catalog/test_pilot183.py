"""Physical ticks, shader contract, layouts and synthetic readbacks. No rendering."""
from copy import deepcopy
from math import dist
import json
import unittest

import checks183 as checks
import guide183 as guide
import mow183 as model
import pilot183 as pilot
import score183 as score


def sample(r,i,generation):
    draws,clears=checks.counts(r)
    f=score.frame(r)
    tr=dict(frame=i,pose=r,state=checks.expected(r),parcels=1,orientation=1,
            cx=1.28,cz=.96+160/180,span=3.6,elevation=36.869898,seconds=r['clock']/60,
            generation=generation,draws=draws,erases=clears,mask=f['mask'],roots=[],
            pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,left=[40]*35,top=[162]*35,
            right=[1038]*35,bottom=[925]*35)
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    pix[2:4]=[37000,3600]
    pix[10:14]=[q*25 for q in f['histogram']]
    pix[14]=63000
    if r['scene']==2:
        if r['clock']<=222:
            pix[8:10]=[5500,5200]
        pix[17]=180000
        pix[23]=256*192
    else:
        pix[4:8]=[158000,500*f['short'],7200,230]
        x,_,z=f['robotCm']
        dot(22,80,*score.project(x,36,z))
        if r['feed']:
            pix[24]=256*192-38
            dot(25,38,*score.monitor(x,z))
        else:
            tr['roots']=[16 if q==8 else 15 for q in f['heightsCm']]
            pix[15:17]=[tr['roots'].count(k)*144 for k in (15,16)]
    for j,(x,z) in enumerate(score.probes(r)):
        dot(27+j,285,367,226+69*j)
        if not r['bent'] or j!=2:
            dot(31+j,160,*score.project(x,0,z))
        pix[19+j]=12*(24 if r['scene']==2 else 6)*score.readings(r)[j]
    pix[1]=1080**2-sum(pix)
    tr['safe']=pix[:]
    tr['safe'][1]-=1080**2-1024*780
    return tr


class TestPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.report=model.report()
        cls.trace=[]
        generation=0
        last=None
        for i,row in enumerate(cls.rows):
            if not last or last['scene']!=row['scene'] or row['clock']<last['clock']:
                generation+=1
            cls.trace.append(sample(row,i,generation))
            last=row

    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],230)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_cue_contract(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            if i%3:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),scene=0))

    def test_guide_glyphs_and_clear_plates(self):
        for lang in ('ko','en'):
            for i in score.CUES:
                for tick in range(61):
                    texts=guide.layout(score.pose(i,tick),lang)
                    self.assertEqual(len(texts),7)
                    for j,(text,x,y,face,color) in enumerate(texts):
                        l,a,h,b=face.getbbox(text)
                        self.assertTrue(52<=x+l<x+h<=1028,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        if j<3:
                            self.assertTrue(0<=y+a<y+b<=150 or 930<=y+a<y+b<1080,text)
                        elif j==3:
                            self.assertTrue(166<=y+a<y+b<220 and x+h<330,text)
                        else:
                            self.assertTrue(381<=x+l<x+h<686,text)
                            self.assertTrue(193<y+a-69*(j-4)<y+b-69*(j-4)<249,text)

    def test_map_panel_and_motion(self):
        for r in self.rows:
            f=score.frame(r)
            if f['robotCm']:
                x,_,z=f['robotCm']
                p=score.project(x,36,z)
                self.assertTrue(150<p[0]<930 and 440<p[1]<910)
                for a,b in score.probes(r)[:2 if r['bent'] else 3]:
                    self.assertGreater(dist(p,score.project(a,0,b)),16)
                if r['feed']:
                    u,v=score.monitor(x,z)
                    self.assertTrue(62+4<u<318-4 and 220+4<v<412-4)
        self.assertEqual(score.readings(score.pose(17,60)),[8,36,36])
        self.assertEqual(score.readings(score.pose(29,60)),[8,36,8])
        self.assertEqual(score.readings(score.pose(53,60)),[3,6,9])

    def test_physical_steps_are_not_skipped(self):
        for i,t in [(13,52),(19,72),(21,72),(23,187),(29,330)]:
            self.assertEqual(score.pose(i,60)['clock'],t)
        self.assertEqual(score.pose(14,1)['clock'],53)
        self.assertEqual(checks.counts(score.pose(19,60)),(43,73))
        self.assertEqual(checks.counts(score.pose(21,60)),(43,1))
        self.assertEqual(checks.counts(score.pose(29,60)),(194,1))
        self.assertEqual(checks.counts(score.pose(53,60)),(6,1))
        self.assertEqual(score.frame(score.pose(50,60))['bootsCm'][0][1],18)
        for t in range(30,181,30):
            self.assertIn(t,{r['clock'] for r in self.rows if r['scene']==2})

    def test_synthetic_readbacks(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            r=tr['pose']
            _,issues=checks.assess(r,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((r['clock'],r['scene'],r['feed']))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['shortCounts'],[4,20,41,82])
        self.assertEqual(result['snowDepthCm'],[3,6,9])
        self.assertEqual(result['lit'],[501,1002,47,94,141,188,235,282,282])
        self.assertEqual(result['fullMapReadbacks'],230)
        hashes[f'{self.ids[54,60]:05}.png']=hashes[f'{self.ids[54,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([54,'Missing change'],flags)

    def test_corrupt_trace_rejected(self):
        for i,k in [(5,5),(8,4),(13,10),(14,16),(18,22),(31,19),(42,17),(47,23),
                    (48,8),(53,21),(56,25)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k,key in [(23,7,'roots'),(42,411,'mask'),(56,25,'sumY'),(55,3,'top')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        j=self.ids[23,60]
        tr=deepcopy(self.trace[j])
        tr['mask']=sum([tr['mask'][j*64:j*64+64] for j in reversed(range(48))],[])
        self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        tr=deepcopy(self.trace[j])
        tr['erases']+=1
        self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])

    def test_source_keeps_gpu_state(self):
        source=(pilot.P/'Mow183.cs.txt').read_text('utf8')
        shader=(pilot.P/'Mow183.shader.txt').read_text('utf8')
        for word in ('RenderBufferLoadAction.Load','RenderBufferStoreAction.Store',
                     'FilterMode.Point','RenderTextureReadWrite.Linear','Target(64,48,0)',
                     'Target(256,192,24)','last+1','tick==0 || scene==1'):
            self.assertIn(word,source)
        for word in ('BlendOp Max','_Marks183.Load','Read183(v.source.xy)',
                     'p.y-=.09*q','_Monitor183.Load','UNITY_UV_STARTS_AT_TOP'):
            self.assertIn(word,shader)


if __name__=='__main__':
    unittest.main()
