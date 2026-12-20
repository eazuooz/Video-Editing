"""Synthetic mask tests for the two-lane survey. No media access."""
from copy import deepcopy
import json
import unittest
import borrow163 as model
import checks163 as checks
import guide163 as guide
import pilot163 as pilot
import score163 as score


def sample(row,j):
    r=dict(frame=j,pose=row,states=score.expected(row),orientation=1,parcels=1,
           seconds=row['clock']/60,cx=2.65,cz=5/6,elevation=36.869898,span=9,
           pixels=[0]*26,sumX=[0]*26,sumY=[0]*26,top=[170]*26,bottom=[907]*26,
           left=[33]*26,right=[1050]*26,button=[],floor=[])
    pix=r['pixels']
    pix[2:6]=[68000,16000,26000,3800]
    def set_center(k,x,y):
        r['sumX'][k]=round((x-.5)*pix[k])
        r['sumY'][k]=round((y-.5)*pix[k])
    for lane,s in enumerate(r['states']):
        k=6+10*lane
        turtle=row['lower' if lane else 'upper']==1
        x,y=222+1.2*s['xCm'],420+360*lane
        bars=row['view'] in (9,10)
        pix[k:k+10]=[5300,1400,760+s['elapsed'],266,360,2470*s['ripple'],412,336,
                     16*round(4*s['modeLeft']/3) if bars else 2300,
                     16*round(8*s['actionLeft']/3) if bars else 0]
        set_center(k+3,x+(64.8 if turtle else 50.4),y-.96*s['yCm']-(47.04 if turtle else 84.48))
        set_center(k+7,x,y+89)
        r['floor'].extend({0:[3]*3,150:[2,3,3],600:[2]*3}[s['waterEndCm']])
        r['button'].append(checks.BUTTON[s['slot']])
    pix[1]=1080**2-sum(pix)
    r['safe']=pix[:]
    r['safe'][1]-=1080**2-1024*780
    return r


class TestPond(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score.poses()
        cls.ids={(r['id'],r['tick']):j for j,r in enumerate(cls.rows)}
        cls.trace=[sample(r,j) for j,r in enumerate(cls.rows)]
        cls.report=model.report()

    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['count'],201)
        self.assertIn(b'/Box_1.fbx',settings)
        self.assertEqual([json.loads(line) for line in data.splitlines()],self.rows)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))

    def test_cues_and_transition_ticks(self):
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertTrue(set(score.KEYS)<=self.ids.keys())
        self.assertEqual({r[k] for r in self.rows for k in ('upper','lower')},set(range(8)))
        for i in score.CUES:
            if i%3:
                self.assertEqual(score.pose(i,0)['clock'],score.pose(i-1,60)['clock'])
            for t in score.EXTRA.get(i,()):
                self.assertTrue(any(r['id']==i and r['clock']==t for r in self.rows))
        for args in ((2,0),(57,0),(3,True),(45,61),(7,-2)):
            self.assertRaises(ValueError,score.pose,*args)
        self.assertRaises(ValueError,score.expected,dict(score.pose(8,60),lower=6))

    def test_phone_text(self):
        for i in score.CUES:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,face,_ in guide.layout(r,lang):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertTrue(0<=y+b<y+d<=150 or 930<=y+b<y+d<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
        for text in ('대여','동작','Loan','Action',*(s for words in guide.NAMES for s in words)):
            self.assertTrue(set(map(ord,text))<=guide._glyphs())
            self.assertLess(guide.font(40).getlength(text),189)
        for y in (420,780):
            for t in ('0','1','2','3','4','m'):
                _,a,_,b=guide.font(38).getbbox(t,anchor='mm')
                self.assertGreater(y+116+a-3,y+95)
                self.assertLess(y+116+b+3,min(930,y+144))

    def test_diagnostics(self):
        for j,tr in enumerate(self.trace):
            _,flags=checks.assess(self.rows[j],j,tr,self.report)
            self.assertFalse(flags,(j,flags))
        flags=[]
        hashes={f'{j:05}.png':str(t['states']) for j,t in enumerate(self.trace)}
        summary=checks.comparisons(self.ids,self.trace,hashes,flags)
        self.assertEqual(flags,[])
        self.assertEqual(summary['signalOnly'],[[300,0],[0,0]])
        self.assertEqual(summary['withPaddles'],[[300,0],[300,0]])
        self.assertEqual(summary['bank'],[[275,0],[150,0]])
        self.assertEqual(summary['latePress'],[[300,0],[150,0]])
        self.assertEqual(summary['ownAction'],[[330,0],[360,100]])
        self.assertEqual(summary['landing'],[[360,0],[420,0]])
        self.assertEqual(summary['neverBorrowed'],[[180,100],[360,100]])

    def test_missing_effects(self):
        for cue,k in ((8,21),(20,21),(28,14),(29,25),(47,19),(47,23)):
            idx=self.ids[cue,30 if cue==20 else 60]
            tr=deepcopy(self.trace[idx])
            for key in ('pixels','safe'):
                tr[key][1]+=tr[key][k]
                tr[key][k]=0
            if cue==29:
                tr['pixels'][1]-=1
                tr['pixels'][k]=1
                tr['safe'][1]-=1
                tr['safe'][k]=1
            self.assertTrue(checks.assess(tr['pose'],idx,tr,self.report)[1],cue)

    def test_wrong_axis_or_state(self):
        for cue,key,k,value in ((47,'sumY',19,0),(44,'button',1,0),(20,'floor',4,2),
                                 (14,'top',5,149),(50,'sumX',23,100)):
            idx=self.ids[cue,60]
            tr=deepcopy(self.trace[idx])
            tr[key][k]=value
            self.assertTrue(checks.assess(tr['pose'],idx,tr,self.report)[1])
        idx=self.ids[32,60]
        tr=deepcopy(self.trace[idx])
        tr['states'][1]['cancelled']=0
        self.assertRaises(AssertionError,checks.assess,tr['pose'],idx,tr,self.report)


if __name__=='__main__':
    unittest.main()
