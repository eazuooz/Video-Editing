"""No capture. Match the physical clocks, phone bounds and synthetic readbacks."""
from copy import deepcopy
import json
from math import cos, dist, radians, sin
import unittest

import checks175 as checks
import guide175 as guide
import pilot175 as pilot
import score175 as score
import seat175 as model


def sample(row,i):
    s=score.expected(row)
    tr=dict(frame=i,pose=row,state=dict(s,measure=checks.physical(row)),parcels=1,
            orientation=-1,**checks.camera(row),pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,
            left=[32]*35,top=[165]*35,right=[1030]*35,bottom=[922]*35,
            cells=[21,22,23,24],colors=[checks.COLORS[c] for c in score.circuit(row)])
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    pix[2:5]=[4500,4000,3100]
    pix[20]=62000
    for j in range(4):
        dot(21+j,1010,95+245*j,207)
    if row['mode']:
        pix[25]=18500
        pix[26:29]=checks.grid(row)
    if row['mode']==1:
        dot(28,224,57,325+39*row['value'])
    if row['focus']:
        pix[29]=960
    if row['view']<=15:
        pix[5:14]=[14000,28000,2000,2900,240,34000,0,1200,1400]
    else:
        pix[7]=320 if s['b']==2 else 0
        pix[10:12]=[8700,8500]
        pix[30]=520 if s['count']==1 else 0
        pix[31]=1800 if s['count']==2 else 0
        pix[34]=936 if s['owner']>=0 else 0
    for k,xy in checks.markers(row).items():
        dot(k,612 if k>=32 else 150,*xy)
    pix[1]=1080**2-sum(pix)
    tr['safe']=pix[:]
    tr['safe'][1]-=1080**2-1024*780
    return tr


class TestRoom(unittest.TestCase):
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

    def test_sampling(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({score.frame(r)['case'] for r in self.rows},{'switch','blocked','unsafe','retry'})
        for i in score.CUES:
            seq=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(seq,sorted(seq))
            if i%3:
                self.assertEqual(seq[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.expected,dict(score.pose(44,60),clock=117))

    def test_two_distinct_counts(self):
        for mode,values in [(1,range(8)),(2,range(3,21))]:
            self.assertEqual({r['value'] for r in self.rows if r['mode']==mode},set(values))
        self.assertEqual(checks.grid(score.pose(11,60)),[9360,9360,224])
        self.assertEqual(checks.grid(score.pose(14,60)),[15600,0,0])
        self.assertEqual(checks.grid(score.pose(50,60)),[8*66*32,0,66*32])
        self.assertEqual(self.report['single']['twentyToggles'],1<<20)
        self.assertEqual(self.report['orderedPairs'],9)

    def test_language_width_and_lamp_gaps(self):
        for i in score.CUES:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,face,color in guide.layout(r,lang):
                        l,a,h,b=face.getbbox(text)
                        self.assertTrue(52<=x+l<x+h<=1028,text)
                        self.assertTrue(0<=y+a<y+b<=150 or 930<=y+a<y+b<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                    for j,(text,x,y,face,color) in enumerate(guide.labels(guide.lamps(r,lang))):
                        l,a,h,b=face.getbbox(text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        self.assertTrue(113+245*j<x+l<x+h<291+245*j,text)
                        self.assertTrue(169<y+a<y+b<245)

    def test_grips_and_projected_markers(self):
        x,y,z=model.CUP_UP
        a=radians(model.frame('switch',0)['cupTilt'])
        spout=(x-13.1*sin(a)-6.2*cos(a),y+13.1*cos(a)-6.2*sin(a),z-4)
        self.assertLess(dist(spout,(0,118.6,17)),1)
        for t in range(166):
            f=model.frame('switch',t)
            for j,sign in enumerate((-1,1)):
                x,y,z=f['handsCm'][j]
                self.assertLess(dist((x+5*sign,y,z+7.1),(17*sign,100,0)),71)
        for r in self.rows:
            marks=checks.markers(r)
            for k,(x,y) in marks.items():
                self.assertTrue(50<x<1030 and 250<y<910)
                if r['view']<=15:
                    self.assertGreater(min(dist((x,y),p) for n,p in marks.items() if n!=k),15)
        for i in (42,44,45):
            f=score.frame(score.pose(i,60))
            self.assertEqual(f['cupCm'],list(model.CUP_DOWN))
        self.assertEqual(checks.markers(score.pose(45,60))[17],score.project(model.BOOK_UP))

    def test_transition_and_replanning(self):
        self.assertEqual(score.circuit(score.pose(32,60)),[0,3,3,3])
        self.assertEqual(score.circuit(score.pose(33,60)),[1,0,2,2])
        self.assertEqual(score.circuit(score.pose(36,60)),[1,0,1,0])
        self.assertEqual(score.circuit(score.pose(42,60)),[1,0,0,0])
        self.assertEqual(score.circuit(score.pose(44,60)),[1,1,1,0])
        self.assertEqual(score.circuit(score.pose(45,60)),[1,1,1,1])
        for i,needed in [(53,[119,120]),(55,[59,60,120]),(56,[179,180,299,300])]:
            self.assertTrue(set(needed)<={r['clock'] for r in self.rows if r['id']==i})
        self.assertEqual(score.frame(score.pose(55,26))['actions'][1],'drink')
        self.assertEqual(score.frame(score.pose(55,27))['actions'][1],'stretch')

    def test_trace_and_comparisons(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            q=tr['pose']
            _,issues=checks.assess(q,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((q['clock'],tr['state'],q['mode'],q['value']))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['grips'],[[0,1],[0,0],[2,2],[2,2]])
        self.assertEqual(result['countedPairs'],9)
        self.assertEqual(result['allocatedAndSeated'],[[0,1],[1,0],[1,0],[1,1]])
        hashes[f'{self.ids[44,60]:05}.png']=hashes[f'{self.ids[44,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([44,'Missing change'],flags)

    def test_reject_corrupt_measurement(self):
        for i,k in [(6,4),(8,6),(11,28),(14,26),(22,7),(26,9),(38,29),(42,15),(45,17),
                    (53,31),(54,34),(56,33)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k,key in [(33,2,'colors'),(45,17,'sumY'),(47,3,'top'),(53,1,'cells')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[44,60]
        tr=deepcopy(self.trace[j])
        tr['state']['measure'][0]+=1
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)


if __name__=='__main__':
    unittest.main()
