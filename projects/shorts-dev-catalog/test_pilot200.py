"""CPU-only postcard geometry, phase, guide and readback tests."""
from copy import deepcopy
import json
import unittest

import card200 as model
import checks200 as checks
import guide200 as guide
import pilot200 as pilot
import score200 as score


def sample(r,j):
    """Synthetic areas and centroids, exclusively for unit tests of the checks."""
    e=checks.expected(r)
    tr=dict(pose=r,state=e,frame=j,span=1080,elevation=90,cx=0,cz=0,seconds=r['clock']/60,
            parcels=1,orientation=-1,front=[],pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,
            left=[40]*35,right=[1040]*35,top=[160]*35,bottom=[920]*35)
    p=tr['pixels']
    def dot(k,n,x,y):
        p[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    cam=r['cam']
    p[3]=2200
    if cam==0:
        dot(14,1260,190,749+e['eye']*1.8)
        dot(22,520,620+7.5*e['nearCenter'],253)
        dot(23,520,620+7.5*e['farCenter'],517)
        p[11:13]=[1440,4320]
        p[20:22]=[19200,44000]
    elif r['view']==4:
        p[4]=63000
        p[16:18]=[60900,4200]
        tr['right'][4],tr['left'][16]=501,585
    elif cam in (1,2):
        p[4]=round(e['volume']*.35)
        dot(11,2000,540,688)
        dot(12,5000,540,308)
        p[13]=1000
        dot(14,870,*score.project(cam,0,0,0))
    elif cam==3:
        tr['front']=checks.front(e['open'])
        p[8]=42500 if e['open'] else 70000
        p[11],p[19]=17700,78000
    else:
        p[5:9]=[43000,43500,5500,3700]
        if r['run']==2:
            p[18]=6000
        if e['volume']:
            p[9]=77000
            tr['right'][5],tr['left'][9]=324,325
            tr['right'][9],tr['left'][6]=754,755
        dot(10,1440,*score.project(cam,500,e['y'],e['z']))
    p[1]=395328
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

    def test_cue_order(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual(set(score.RUNS),set(model.CASES))
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times,reverse=i<=5))
            if i%3 and i!=7:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),run=0))
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),mesh=[]))

    def test_mesh_packet_and_safe_corners(self):
        seen=set()
        for r in self.rows:
            phase=score.frame(r)['phase']
            seen.add(phase)
            data=iter(r['mesh'])
            for part in model.geometry(phase):
                tag,n,m=next(data),next(data),next(data)
                self.assertEqual(tag,score.TAGS[part['kind']])
                vertices=[[next(data)/2 for _ in range(3)] for _ in range(n)]
                faces=[[next(data) for _ in range(next(data))] for _ in range(m)]
                self.assertEqual(vertices,part['xyzCm'])
                self.assertEqual(faces,part['faces'])
                if r['cam']==3 and tag!=8:
                    continue
                for vertex in vertices:
                    x,y=score.project(r['cam'],*vertex)
                    self.assertTrue(28<x<1052 and 150<y<930)
            self.assertIsNone(next(data,None))
        self.assertTrue({'cut'+str(i) for i in range(7)}<=seen)
        for z in (100,300):
            for x in (-z/2,z/2):
                for y in (-.3*z,.3*z):
                    px,py=score.project(1,x,y,z)
                    self.assertTrue(50<px<1030 and 170<py<910)

    def test_guides_at_phone_scale(self):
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
        self.assertIn('모형',guide.clockline(score.pose(31,60),'ko'))

    def test_cut_and_transit(self):
        def s(i,t=60):
            return checks.expected(score.pose(i,t))
        self.assertEqual([s(i)['eye'] for i in (5,6)],[0,30])
        self.assertEqual([s(23,t)['volume'] for t in (0,30,60)],[928000,800000,640000])
        self.assertEqual([s(24,t)['width0'] for t in (0,30,60)],[320,210,100])
        self.assertEqual([s(35,t)['barPieces'] for t in (29,30)],[5,8])
        self.assertEqual([s(i)['support'] for i in (42,43,46,47)],[400,100,100,400])
        self.assertEqual(s(31)['wall']-s(31)['z'],10)
        self.assertEqual([s(i)['y'] for i in (11,41,44,53)],[-125,-125,-125,0])
        self.assertLess(s(52,14)['z'],185)
        self.assertGreater(s(52,16)['z'],185)
        # Even when the marble passes directly through the fence the remaining
        # bar fragments in the high oblique view do not cover its silhouette.
        for kind,part in model.pieces('joined'):
            if kind=='bar':
                ys=[score.project(5,x+500,y,z)[1] for x,y,z in model.vertices(part)]
                self.assertTrue(max(ys)<535-22 or min(ys)>535+22)

    def test_synthetic_validation(self):
        hashes={}
        for i,tr in enumerate(self.trace):
            r=tr['pose']
            _,flags=checks.assess(r,i,tr,self.report)
            self.assertFalse(flags,(i,flags))
            hashes[f'{i:05}.png']=str((r['cam'],tr['state'],r['tick'] if 12<=r['id']<=18 else 0))
        flags=[]
        results=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(results['widthsCm'],[100,300])
        hashes[f'{self.ids[23,60]:05}.png']=hashes[f'{self.ids[23,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([23,'Missing change'],flags)

    def test_broken_masks_and_states(self):
        for i,k,key in [(3,22,'sumX'),(23,12,'sumY'),(31,10,'sumX'),(37,7,'front'),
                        (47,9,'left'),(48,9,'top'),(52,3,'left')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k in [(12,16),(11,18),(24,4),(29,9),(44,7),(52,10)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for key in ('safe','pixels'):
                tr[key][2]+=tr[key][k]
                tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[35,60]
        tr=deepcopy(self.trace[j])
        tr['state']['open']=0
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)

    def test_shader_and_orientation(self):
        source=(pilot.P/'Card200.cs.txt').read_text('utf8')
        shader=(pilot.P/'Card200.shader.txt').read_text('utf8')
        for token in ['UNITY_REVERSED_Z','_Pitch200.z*h','_Turn200','tag/255.']:
            self.assertIn(token,shader)
        self.assertIn('new[]{1,-1}',source)
        self.assertIn('top.a==9 && bottom.b>250 && bottom.a==10',source)


if __name__=='__main__':
    unittest.main()
