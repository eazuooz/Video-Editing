"""Geometry, cue coverage, mobile text, mask rejection. No media or engine."""
from copy import deepcopy
import json
import unittest

import checks188 as checks
import guide188 as guide
import pilot188 as pilot
import score188 as score
import window188 as model


def sample(r,i):
    """Small synthetic trace to exercise failure paths, never saved as evidence."""
    f=score.frame(r)
    tag=(16 if not f else 9 if f['lampCenterVisible']
         else 13 if r['scene']==score.PAINT else 10)
    grid=list(checks.grid(r['scene'],r['clock'],r['layout']))
    tr=dict(frame=i,pose=r,state=checks.expected(r),parcels=1,orientation=1,
            cx=0,cz=0,span=1.8,elevation=90,seconds=r['clock']/60,
            grid=grid,rgb=grid[:],centerTag=tag,lensTag=tag+28,
            pixels=[0]*128,sumX=[0]*128,sumY=[0]*128,left=[40]*128,top=[162]*128,
            right=[1038]*128,bottom=[925]*128)
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    pix[2:4]=[84000,3600]
    for k in grid:
        pix[k]+=1024
    for j,p in enumerate(score.panels(r)[1:]):
        area=p[2]*p[3]
        if r['view'] in (15,16):
            pix[37]=(700-checks.lens_edge(r['clock']))*180
            pix[38]=area-pix[37]
        else:
            pix[38+j*16]=area
    diagram=score.plan(r)
    if diagram:
        eye,glass,hit=diagram
        dot(19,1010,*eye)
        dot(20,309,*hit)
        pix[18],pix[21],pix[22]=3800,1000,8200
    if r['view']==11:
        pix[27]=6*66**2
    if r['view']==17:
        pix[23:25]=[round(f[k][0]*11)*36 for k in ('chairCm','lampCm')]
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
        cls.trace=[sample(r,j) for j,r in enumerate(cls.rows)]

    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],230)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertEqual(cfg['additionalReferences'],['B48','C38'])
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_cue_contract(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertIn(times,[sorted(times),sorted(times,reverse=True)])
            if i%3:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),scene=0))
        self.assertEqual(set(r['layout'] for r in self.rows if r['id']==37),{0,1,2})

    def test_guide_glyphs_and_clear_plates(self):
        for lang in ('ko','en'):
            for i in score.CUES:
                for tick in range(61):
                    texts=guide.layout(score.pose(i,tick),lang)
                    many=i//3 in (1,12)
                    self.assertEqual(len(texts),9 if many else 3)
                    for j,(text,x,y,face,color) in enumerate(texts):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        if j<3:
                            low,high=[(0,78),(78,150),(930,1080)][j]
                            self.assertTrue(low<=y+b<y+d<high,(i,text,y+b,y+d))
                        else:
                            self.assertTrue(841<=y+b<y+d<930)
                            self.assertAlmostEqual(x+(a+c)*.5,222+(j-3)*146,delta=.5)

    def test_cross_sections_and_safe_area(self):
        for i in score.CUES:
            for tick in range(61):
                r=score.pose(i,tick)
                for x,y,w,h,*rest in score.panels(r):
                    self.assertTrue(28<=x-w*.5<x+w*.5<=1052)
                    self.assertTrue(150<=y-h*.5<y+h*.5<=930)
                diagram=score.plan(r)
                if diagram:
                    (x,y),(u,v),(a,b)=diagram
                    self.assertTrue(688<=y<=915 and 685<=b<=916)
                    self.assertAlmostEqual((u-x)*(b-y),(v-y)*(a-x),places=5)
        self.assertEqual(checks.expected(score.pose(23,60))['hitZ'],160)
        self.assertEqual(checks.expected(score.pose(41,60))['hitZ'],80)

    def test_pane_sampling_and_magnification(self):
        self.assertEqual(checks.GRID[187],(.125,-.125))
        self.assertEqual([checks.lens_edge(t) for t in (39,40,41)],[393,350,307])
        self.assertEqual([score.pose(48,t)['clock'] for t in (0,29,30,60)],[40,40,41,41])
        for r in self.rows:
            f=score.frame(r)
            if not f or r['scene']==score.WALLS or r['layout']:
                continue
            x,y=f['lampCm']
            self.assertEqual(checks.surface(r['scene'],r['clock'],0,x-.125,y-.125)==9,
                             f['lampCenterVisible'])
            if r['view'] in (15,16):
                edge=checks.lens_edge(r['clock'])
                for j in (max(edge-1,0),min(edge,699)):
                    at=checks.surface(3,r['clock'],0,x+(j-349.5)*.01,.895)
                    self.assertEqual(at==9,j>=edge)

    def test_synthetic_readbacks(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            r=tr['pose']
            _,issues=checks.assess(r,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((r['clock'],r['scene'],r['probe'],r['layout'],
                                       r['tick'] if r['id']==20 else 0))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['mainSamples'],86250)
        self.assertEqual(result['lensEdgePx'],[350,307])
        self.assertEqual(result['projectedShiftsCm'],[30,60])
        hashes[f'{self.ids[48,60]:05}.png']=hashes[f'{self.ids[48,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([48,'Missing change'],flags)

    def test_corruption(self):
        for i,k,key in [(23,187,'grid'),(44,3,'top'),(30,19,'sumX'),(28,20,'sumY')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        for i,key in [(44,'centerTag'),(48,'lensTag')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        for i,k in [(4,38),(5,3),(20,20),(30,19),(34,27),(48,37),(53,24),(56,54)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))

    def test_shader_contract(self):
        shader=(pilot.P/'Window188.shader.txt').read_text('utf8')
        for word in ('Plane188(p.x,d.x,120,4','Plane188(p.y,d.y,90,6','float3(24,20,96)',
                     'float3(24,-40,80)','float3(16,-54,88)','_Spot188','mode==2?endPoint',
                     'nointerpolation float slot','UNITY_REVERSED_Z'):
            self.assertIn(word,shader)
        source=(pilot.P/'Window188.cs.txt').read_text('utf8')
        self.assertIn('float shift',source)
        self.assertIn('new[]{1,-1}',source)
        self.assertIn('NextPowerOfTwo(mesh.Count),48',source)


if __name__=='__main__':
    unittest.main()
