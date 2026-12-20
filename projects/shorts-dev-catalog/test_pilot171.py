"""Read-only preflight, projected geometry and synthetic readback controls."""
from copy import deepcopy
import json
import unittest
import checks171 as checks
import guide171 as guide
import dodge171 as model
import pilot171 as pilot
import score171 as score


def sample(row,i):
    state=score.expected(row)
    f=score.frame(row)
    cells=checks.tape(row)
    tr=dict(frame=i,pose=row,state=state,parcels=1,orientation=-1,
            seconds=row['clock']/60,cx=0,cz=-1.5,span=1080/112,elevation=53.130102,
            pixels=[0]*25,sumX=[0]*25,sumY=[0]*25,left=[36]*25,top=[160]*25,
            right=[1035]*25,bottom=[924]*25,cells=cells,colors=[checks.COLORS[t] for t in cells])
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    pix[2:8]=[8500,6000,3800,22000*row['light'],5300,1350]
    if row['light']:
        dot(24,196,*score.project(*f['ringCm']))
    if state['firedAt']!=row['clock']:
        dot(8,290,*score.project(*f['beaconCm']))
    if state['pulse']:
        pix[17]=510
        dot(23,430,*score.project(*f['pulseCm']))
    pix[9]=62000
    dot(10 if state['replyLeft'] else 11,2440,290,225)
    if f['attackPress']:
        dot(12,2440,655,225)
    for k in checks.COLORS:
        pix[k]=cells.count(k)*952
    if row['clock'] in range(55,75):
        dot(16,408,score.cell(row['clock']),900)
    pix[18]=state['replyLeft']*80
    if row['inset']:
        pix[20],pix[22]=46000,4600
        dot(21,780,130+.6*state['gapMm'],612)
    pix[1]=1080**2-sum(pix)
    tr['safe']=pix[:]
    tr['safe'][1]-=1080**2-1024*780
    return tr


class TestGate(unittest.TestCase):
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
        self.assertEqual(cfg['count'],208)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_sampling_and_edges(self):
        self.assertEqual(len(self.rows),len(self.ids))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({score.frame(r)['case'] for r in self.rows},
                         {'counter','idle','empty','near','ready','early','expired'})
        for i,times in score.EXTRA.items():
            self.assertTrue(set(times)<={r['clock'] for r in self.rows if r['id']==i})
        for i in score.CUES:
            if i%3:
                self.assertEqual(score.pose(i,0)['clock'],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.expected,dict(score.pose(30,60),dodge=55))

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
        for lang in ('ko','en'):
            for j,(text,x,y,face,color) in enumerate(guide.labels(True,lang)):
                l,a,h,b=face.getbbox(text)
                self.assertGreaterEqual(face.size*375/1080,13)
                if j<2:
                    self.assertTrue(327<x+l<x+h<618 and 176<y+a<y+b<266)
                else:
                    self.assertTrue(50<x+l<x+h<290 and (502<y+a<y+b<570 or 654<y+a<y+b<718))

    def test_camera_and_inset(self):
        self.assertEqual(score.project(0,40,0),(540,378.72))
        for r in self.rows:
            f=score.frame(r)
            x,y=score.project(*f['beaconCm'])
            self.assertTrue(28<x-68<x+68<1052 and 289<y-54<y+54<872)
            if f['ringCm']:
                x,y=score.project(*f['ringCm'])
                self.assertTrue(28<x-135<x+135<1052 and 150<y-112<y+112<872)
                self.assertTrue(y-112>289 or x-135>722)
                if r['inset']:
                    self.assertGreater(x-135,290)
                    g=score.expected(r)['gapMm']
                    self.assertTrue(64<130+.6*g-6<130+.6*g+6<250)
            if f['pulseCm']:
                x,y=score.project(*f['pulseCm'])
                self.assertEqual(x,540)
                self.assertTrue(290<y-18<y+18<872)

    def test_timer_is_anchored_to_the_press(self):
        for i,t in [(53,29),(53,30),(32,60),(45,60)]:
            r=score.pose(i,t)
            cells=checks.tape(r)
            self.assertEqual(cells.count(14),5)
            self.assertEqual(cells.count(15),13)
            self.assertEqual(cells.index(14)+55,r['dodge'])
            self.assertEqual(cells[5]==14,score.frame(r)['bonusWindow'])
        self.assertEqual(checks.tape(score.pose(12,60)),[19]*20)
        self.assertEqual([score.frame(score.pose(i,60))['body'] for i in (25,28,29)],
                         [False,False,True])

    def test_complete_traces(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            q=tr['pose']
            _,issues=checks.assess(q,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            hashes[f'{j:05}.png']=str((tr['state'],q['clock'],q['inset']))
        flags=[]
        result=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(result['missMm'],40)
        self.assertEqual((result['detected'],result['firstBody']),(60,62))
        self.assertEqual(result['protectedContact'],[[62,63,64,65]]*2)
        self.assertEqual(result['chanceTicksLeft'],[24,1,0])
        self.assertEqual(result['pulsesOnPress'],[False,True,False,False])
        hashes[f'{self.ids[53,60]:05}.png']=hashes[f'{self.ids[53,0]:05}.png']
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertIn([53,'Missing motion'],flags)

    def test_reject_broken_proof(self):
        for i,k in [(8,5),(25,7),(25,21),(32,10),(32,14),(34,8),(36,12),(38,23),(40,18),(45,16)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        for i,k,key in [(32,24,'sumX'),(26,21,'sumY'),(25,3,'top'),(53,5,'colors'),(53,5,'cells')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        j=self.ids[32,60]
        tr=deepcopy(self.trace[j])
        tr['state']['awardedAt']=-1
        self.assertRaises(AssertionError,checks.assess,tr['pose'],j,tr,self.report)


if __name__=='__main__':
    unittest.main()
