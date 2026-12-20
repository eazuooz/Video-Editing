"""Physical timing, text layout and synthetic readback rejection. No rendering."""
from copy import deepcopy
import json
import unittest

import bell192 as model
import checks192 as checks
import guide192 as guide
import pilot192 as pilot
import score192 as score


def sample(row,i):
    """Synthetic masks only. Real evidence always comes from engine readback."""
    f=score.frame(row)
    s=checks.expected(row)
    tr=dict(frame=i,pose=row,state=s,parcels=1,orientation=1,cx=s['eyeX'],cz=s['eyeZ'],
            span=880,elevation=checks.degrees(checks.atan2(920,540)),seconds=row['clock']/60,
            pixels=[0]*35,sumX=[0]*35,sumY=[0]*35,left=[44]*35,top=[167]*35,
            right=[1035]*35,bottom=[907]*35)
    pix=tr['pixels']
    def dot(k,n,x,y):
        pix[k]=n
        tr['sumX'][k]=round(n*(x-.5))
        tr['sumY'][k]=round(n*(y-.5))
    for k,name,n in [(4,'A',3550),(5,'B',4500),(7,'player',1400),(3,'player',120)]:
        l,t,r,b=f['boxes'][name]
        pix[k]=n
        tr['left'][k],tr['top'][k]=l+4,t+4
        tr['right'][k],tr['bottom'][k]=r-4,b-4
    pix[8:10]=[95,120]
    dot(10,310,*[sum(v)/3 for v in zip(*checks.heading_triangle(f))])
    marker=s['marker']
    if marker:
        dot(marker,997,s['badgeX'],s['badgeY'])
        dot(24,676,*score.map_point(row,*model.BELLS[f['focus']]))
        pix[14]=600
    for k,c in zip(('red','green','blue'),checks.color(row,marker)):
        tr[k]=997*c
    x,y=score.map_point(row,*f['posCm'])
    dx,dz=f['forward']
    pix[18:20]=[70000,980]
    dot(20,314,x,y)
    dot(21,230,x+dx*19,y-dz*19)
    for j,q in enumerate(model.BELLS.values()):
        dot(22+j,448,*score.map_point(row,*q))
    pix[25]=32000
    vx,vy=((0,0),(1,0),(-1,0),(0,-1),(0,1))[s['input']]
    dot(25+s['input'] if s['input'] else 30,625,803+5*vx,224+5*vy)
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
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual(self.rows,[json.loads(line) for line in data.splitlines()])

    def test_cue_contract(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertEqual(len(score.KEYS),54)
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual(set(score.RUNS),set(model.CASES))
        for i in score.CUES:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            if i%3:
                self.assertEqual(times[0],score.pose(i-1,60)['clock'])
        for args in [(3,-1),(4,True),(41,61),(2,0),(57,0)]:
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.frame,dict(score.pose(18,60),run=0))

    def test_guide_glyphs_and_input_card(self):
        for lang in ('ko','en'):
            for i in score.CUES:
                for tick in range(61):
                    texts=guide.layout(score.pose(i,tick),lang)
                    self.assertEqual(len(texts),4)
                    for j,(text,x,y,face,color) in enumerate(texts):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        if j<3:
                            low,high=[(0,78),(78,150),(930,1080)][j]
                            self.assertTrue(low<=y+b<y+d<high,(i,text,y+b,y+d))
                        else:
                            self.assertTrue(847<x+a<x+c<1032 and 173<=y+b<y+d<276)

    def test_visibility_and_overlay_offsets(self):
        for case in model.CASES:
            k=model.CASES.index(case)
            plate=score.HIGH if k>=4 else score.LOW
            for t in range(121):
                f=model.frame(case,t)
                for rect in (plate,score.PAD):
                    self.assertGreater(min(model._gap(box,rect) for box in f['boxes'].values()),20)
                u,v=zip(*checks.heading_triangle(f))
                box=[min(u),min(v),max(u),max(v)]
                self.assertGreater(min(model._gap(box,body) for body in f['boxes'].values()),2)
                self.assertGreater(min(model._gap(box,plate),model._gap(box,score.PAD)),2)
                x,y=score.map_point({'run':k},*f['posCm'])
                u,v=f['forward']
                length=32 if k>=4 else 37
                self.assertTrue(plate[0]+2<=x+u*length<=plate[2]-2)
                self.assertTrue(plate[1]+2<=y-v*length<=plate[3]-2)
                if f['focus']:
                    x,y=model.project(f['camera'],f['cue']['atCm'])
                    y-=16
                    box=[x-32,y-36,x+32,y+26]
                    self.assertGreater(min(model._gap(box,score.PAD),model._gap(box,plate),
                                           model._margin(box)),30)

    def test_controls_and_threshold(self):
        def state(i,t=60):
            return checks.expected(score.pose(i,t))
        for i,d in [(22,1),(26,1),(28,2),(29,2),(30,3),(31,4),(32,4),(35,3)]:
            self.assertEqual(state(i)['input'],d)
        self.assertEqual([state(i)['marker'] for i in [13,14,37,40,45,46,48,49]],
                         [0,11,0,11,12,13,12,13])
        self.assertEqual([state(i)['rangeB'] for i in [52,53]],[205,200])
        self.assertEqual([state(i)['reach'] for i in [52,53]],[0,1])
        self.assertEqual(state(45)['cam'],state(46)['cam'])
        self.assertEqual(guide.layout(score.pose(37,0),'ko'),guide.layout(score.pose(37,60),'ko'))
        self.assertNotEqual(guide.layout(score.pose(52,60),'en'),guide.layout(score.pose(53,60),'en'))

    def test_synthetic_checks(self):
        hashes={}
        for j,tr in enumerate(self.trace):
            r=tr['pose']
            _,issues=checks.assess(r,j,tr,self.report)
            self.assertFalse(issues,(j,issues))
            s=tr['state']
            hashes[f'{j:05}.png']=str([float(s[k]) for k in ('x','z','cam','input','yaw','marker','badgeX','badgeY')])
        flags=[]
        results=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertFalse(flags,flags)
        self.assertEqual(results['angles'],[90,0,45,90])
        self.assertTrue(results['noMarkerHeld'])
        hashes[f'{self.ids[37,60]:05}.png']='different'
        checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertTrue(any('revealed' in s for s in flags))

    def test_bad_trace(self):
        for i,k,key in [(23,3,'top'),(30,20,'sumX'),(28,21,'sumY'),(46,13,'sumX')]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            tr[key][k]=-1
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])
        for i,k in [(4,3),(5,5),(20,11),(22,26),(26,19),(28,27),(46,13),(53,24)]:
            j=self.ids[i,60]
            tr=deepcopy(self.trace[j])
            for name in ('pixels','safe'):
                a=tr[name]
                a[1]+=a[k]
                a[k]=0
            self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1],(i,k))
        j=self.ids[46,60]
        tr=deepcopy(self.trace[j])
        tr['green']=0
        self.assertTrue(checks.assess(tr['pose'],j,tr,self.report)[1])

    def test_shader_projection(self):
        shader=(pilot.P/'Bell192.shader.txt').read_text('utf8')
        for word in ('UNITY_REVERSED_Z','normalize(float2(540.,920.))','float h=p.y-1015;',
                     'screen.y*=_Axes192.x','p.x/540.','p.z/540.'):
            self.assertIn(word,shader)
        source=(pilot.P/'Bell192.cs.txt').read_text('utf8')
        self.assertIn('new[]{1,-1}',source)
        self.assertIn('Span=880',source)


if __name__=='__main__':
    unittest.main()
