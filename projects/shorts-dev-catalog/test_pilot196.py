"""Synthetic map/contour traces, cue alignment and protected phone labels."""
from copy import deepcopy
import json
import unittest

import checks196 as checks
import guide196 as guide
import pilot196 as pilot
import score196 as score
import wash196 as model


def sample(row,i):
    """A small offline stand-in for verifier unit tests. Never written."""
    f=score.frame(row)
    state=checks.expected(row)
    tr=dict(frame=i,pose=row,state=state,parcels=1,orientation=1,cx=100,cz=90,span=270,
            elevation=36.869898,seconds=row['clock']/60,
            pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,left=[40]*35,top=[160]*35,
            right=[1038]*35,bottom=[915]*35)
    pix=tr['pixels']
    pix[2:4]=[123000,4100]
    if score.diagram(row):
        tr['samples']=score.axis(row,f)
        tr['mainAxis']=tr['samples'][:]
        pix[22]=40000 if row['run']==3 else 53000
        pix[21]=800*400-pix[22]
        if row['run']==3:
            pix[24:26]=[26000,26000]
        else:
            pix[26]=59000
        pix[27]=4800
        pix[23]=800*160-sum(pix[24:28])
        pix[29]=sum(tr['samples'])*4*34
        pix[28]=804*34-pix[29]
    else:
        tr['samples']=f['floor']+f['wall']
        state['cells']=tr['samples']+[0]*(1600-f['cells'])
        for wall,key in enumerate(('floor','wall')):
            for k in range(3):
                pix[4+wall*3+k]=round(f[key].count(k)*(3.2 if wall else 2.4)*4*row['cell']**2)
        if row['view']==12 and row['clock']>=90:
            overlap=set(model.indices(model.COUNT[0]))&set(model.indices(model.COUNT[2]))
            for j in overlap:
                state['cells'][j]+=4
            pix[20]=3300
            pix[5]-=pix[20]
        jet=score.sweep(row)
        if jet:
            x,wall=jet
            pix[14]=30*(320 if wall else 240)
            pix[7 if wall else 4]-=pix[14]
            tr['sumX'][14]=int((140+4*x-.5)*pix[14])
            tr['sumY'][14]=int(((356 if wall else 636)-.5)*pix[14])
            pix[17]=2150
        n=f['cells']//2 if row['view']<=5 else f['cells']
        pix[15:17]=[round(f[k]*800*46/n) for k in ('blue','orange')]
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
        self.assertEqual(cfg['additionalReferences'],['C61'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_score(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({r['run'] for r in self.rows},set(range(5)))
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            if i%3:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),run=0))

    def test_guide_glyphs_and_areas(self):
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
        for i,label in [(10,'37.5%'),(13,'16%'),(35,'8%'),(41,'14%'),(44,'22%'),
                        (46,'19.5%'),(53,'14%'),(55,'7%'),(56,'0%')]:
            self.assertIn(label,guide.clockline(score.pose(i,60),'ko'))

    def test_cell_samples_are_inside(self):
        for cell in (10,5):
            for surface in model.SURFACES:
                for j in range(100//cell):
                    for i in range(200//cell):
                        px=140+(2*i+1)*2*cell+.5
                        py=((756-(2*j+1)*(6*cell//5)) if surface=='floor'
                            else (516-(2*j+1)*(8*cell//5)))+.5
                        x=(px-140)/4
                        v=(756-py)/2.4 if surface=='floor' else (516-py)/3.2
                        self.assertEqual(model.address(surface,x,v,cell),j*(200//cell)+i)
                        self.assertLess(abs(x-(i+.5)*cell),1.2)
                        self.assertTrue(140<px<940 and 196<py<756)

    def test_shape_vs_count(self):
        def layers(i):
            row=score.pose(i,60)
            f=score.frame(row)
            self.assertNotIn('marked',f)
            return score.axis(row,f)
        self.assertFalse(layers(20)[100])
        self.assertTrue(layers(26)[100])
        self.assertTrue(layers(28)[60])
        self.assertFalse(layers(29)[60])
        self.assertEqual([sum(layers(i)) for i in (20,26,28,29)],[82,101,161,123])
        for i in (33,35,41,44,46):
            f=score.frame(score.pose(i,60))
            self.assertNotIn('axis',f)

    def test_repeated_water_is_really_reapplied(self):
        previous=score.pose(50,60)
        after=score.pose(53,60)
        self.assertEqual(previous['ops'][-160:],after['ops'][-160:])
        self.assertEqual(after['ops'][:-160],previous['ops'])
        self.assertEqual({score.pose(i,t)['repeat'] for i in (51,52,53) for t in range(61)},
                         set(range(21)))
        cells=score.frame(previous)['wall']
        self.assertEqual(sum(cells),0)
        for brush in model.RINSE[:20]:
            self.assertTrue(all(cells[k]==0 for k in model.indices(brush)))
        self.assertEqual(score.sweep(score.pose(49,60)),(55,True))
        self.assertEqual(score.sweep(score.pose(55,60)),(75,False))
        self.assertIsNone(score.sweep(score.pose(56,60)))

    def test_synthetic_checks(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            r=tr['pose']
            _,issues=checks.assess(r,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((r['clock'],r['run'],r['cell'],r['repeat'],r['triple']))
        flags=[]
        results=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(results['axisRuns'],[2,1,1,3])
        self.assertEqual(results['paintedCounts'][-4:],[56,56,28,0])
        hashes[f'{self.ids[52,60]:05}.png']=hashes[f'{self.ids[52,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([52,'Missing change'],flags)

    def test_damage(self):
        for i,k,key in [(23,3,'top'),(49,14,'sumX'),(55,14,'sumY'),(46,15,'top')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        for i in (10,22,26,29,35,38,48,51,56):
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr['samples'][100]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],i)
        j=self.ids[28,60]
        tr=deepcopy(self.trace[j])
        tr['mainAxis'][60]=0
        self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[53,60]
        tr=deepcopy(self.trace[j])
        tr['state']['repeatClears']=10
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)

    def test_shader_contract(self):
        shader=(pilot.P/'Wash196.shader.txt').read_text('utf8')
        for word in ('_Cells196[(side*h+q.y)*w+q.x]','side==0?p.z:p.y','saved&3',
                     'Weight196','weights.x+weights.y+weights.z','UNITY_REVERSED_Z'):
            self.assertIn(word,shader)
        source=(pilot.P/'Wash196.cs.txt').read_text('utf8')
        self.assertIn('new[]{1,-1}',source)
        self.assertIn('cells.SetData(s.cells)',source)
        self.assertIn('cells?.Release()',source)


if __name__=='__main__':
    unittest.main()
