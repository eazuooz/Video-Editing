"""Read-only pilot preflight and synthetic mail-board diagnostics."""
from copy import deepcopy
import json
import unittest
import checks167 as checks
import guide167 as guide
import mail167 as model
import pilot167 as pilot
import score167 as score


def sample(row,i):
    state=score.expected(row)
    trace=dict(frame=i,pose=row,state=state,parcels=state['count'],orientation=-1,
               seconds=row['clock']/60,cx=2.3125,cz=.8125,span=6.75,elevation=53.130102,
               pixels=[0]*46,sumX=[0]*46,sumY=[0]*46,left=[36]*46,top=[160]*46,
               right=[1035]*46,bottom=[916]*46)
    pix=trace['pixels']
    pix[2:10]=[150000,5300,1200 if row['path'] else 0,1750,720,1000,1320,
               7200 if row['spare']>=0 else 0]
    pix[11:15]=[3500 if row['box']>=0 else 0,60*min(240,state['elapsed']),17500,60*state['late']]
    def centroid(k,xy):
        trace['sumX'][k]=round(pix[k]*(xy[0]-.5))
        trace['sumY'][k]=round(pix[k]*(xy[1]-.5))
    centroid(8,checks.courier_point(row))
    for k,xy in enumerate(checks.seals(row)):
        pix[16+k]=9200
        if not checks.can_occlude(row,k):
            pix[32+k]=320
            centroid(32+k,xy)
    pix[1]=1080**2-sum(pix)
    trace['safe']=pix[:]
    trace['safe'][1]-=1080**2-1024*780
    return trace


class TestDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.trace=[sample(r,j) for j,r in enumerate(cls.rows)]
        cls.report=model.report()

    def test_check_without_editor(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],221)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_sampling_and_edges(self):
        self.assertEqual(len(self.rows),len(self.ids))
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({r['scene'] for r in self.rows},set(range(6)))
        for i,times in score.EXTRA.items():
            self.assertTrue(set(times)<={r['clock'] for r in self.rows if r['id']==i})
        for i in score.CUES:
            if i%3:
                self.assertEqual(score.pose(i,0)['clock'],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.expected,dict(score.pose(31,60),target=0))

    def test_phone_width(self):
        for i in score.CUES:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,face,color in guide.layout(r,lang):
                        l,a,h,b=face.getbbox(text)
                        self.assertTrue(52<=x+l<x+h<=1028,text)
                        self.assertTrue(0<=y+a<y+b<=150 or 930<=y+a<y+b<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
        for x,y,w,h in guide.TARGETS.values():
            self.assertTrue(34<=x-w<x+w<1046 and 156<=y-h<y+h<=924)

    def test_clock_and_positions(self):
        self.assertEqual(score.project(0,0,100),(170,644))
        self.assertEqual(score.project(400,0,100),(810,644))
        self.assertAlmostEqual(score.project(100,180,100)[1],471.2)
        for code in model.CASES:
            for t in range(331):
                f=model.frame(code,t)
                x,y=score.project(*f['personCm'])
                self.assertTrue(170<=x<=810 and 516<=y<=644)
                for point in f['boxesCm']:
                    x,y=score.project(*point)
                    self.assertTrue(32<x-56<x+56<1048)
                    self.assertTrue(150<y-112<y+45<930)
        for i,r in enumerate(self.rows):
            f=score.frame(r)
            if r['box']>=0:
                self.assertFalse(checks.can_occlude(r,r['box']))
                self.assertIn(r['target'],f['free'])
            if r['view']==17:
                self.assertEqual((r['clock'],r['box']),(0,-1))
        self.assertEqual([score.pose(i,60)['spare'] for i in (20,27,29,35,38,41,46)],
                         [0,6,5,6,7,8,-1])

    def test_complete_traces(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            q=tr['pose']
            _,issues=checks.assess(q,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((tr['state'],q['path'],q['box']))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['clearanceCm'],45)
        self.assertEqual(result['arrivalTicks'],[120,180,270,240])
        self.assertEqual(result['parcelTotals'],[13]*5+[14])
        self.assertEqual(result['deadlinePixels'],[0,1800])
        hashes[f'{self.ids[31,60]:05}.png']=hashes[f'{self.ids[31,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([31,'Missing motion'],flags)

    def test_reject_broken_proof(self):
        for i,k in [(17,14),(20,9),(31,11),(31,37),(40,8),(41,12)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k,key in [(10,8,'sumX'),(26,36,'sumY'),(17,3,'top')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[31,60]
        tr=deepcopy(self.trace[j])
        tr['state']['boxes'][16]=120
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)


if __name__=='__main__':
    unittest.main()
