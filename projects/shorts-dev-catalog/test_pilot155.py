"""Synthetic camera records and numeric optics checks. No rendering or editor needed."""
from copy import deepcopy
from math import cos, radians
import unittest

import checks155 as checks
import guide155 as guide
import focus155 as model
import pilot155
import score155 as score


def reading(row,j=0):
    p=score.frame(row)
    red=[0]*22
    tags=[5,5,10,10,4,4,1,1,3,3,10,1,1,1,1,1,1,1,1,1,6,7]
    for k,stripe in enumerate(p['stripes'].values()):
        red[2*k:2*k+2]=stripe['red'][:2]
    red[6:10]=[b+p['added'][k%2] for k,b in enumerate((40,50,87,87))]
    red[10:13]=[224,24,24]
    red[13:16]=p['road'] or [180]*3
    if p['day']:
        red[16:20]=p['shadows']['warehouse']['sides']+p['shadows']['crown']['sides']
    red[20:]=[255,255] if p['lit'] else [112,92]
    red=[round(n*model.shade(x,y,p['vignette'])) for n,(x,y) in zip(red,score.POINTS)]
    state=score.expected(row)
    area=round(144*state['dots']*cos(radians(row['yaw']))*(1+row['slide']/800))
    pix=[0,0,0,6300,13400,12030,441,882,324,10700,area,6100,990,1700,4400,4300]+[0]*16
    safe=pix[:]
    safe[1]=1024*780-sum(safe)
    pix[1]=safe[1]
    pix[2]=1080**2-sum(pix)
    top=[223]*32
    top[4]=232-round(.6*row['lift'])
    return dict(frame=j,pose=row,state=state,seconds=row['clock']/60,parcels=2,orientation=1,
                pixels=pix,safe=safe,cx=0,cz=1.875,span=16.875,elevation=53.130102,
                top=top,left=[60]*32,right=[980]*32,bottom=[884]*32,red=red,tags=tags)


def compare(traces):
    ids={(t['pose']['id'],t['pose']['tick']):j for j,t in enumerate(traces)}
    hashes={f'{j:05}.png':str((t['state'],t['pixels'][10],t['top'][4])) for j,t in enumerate(traces)}
    flags=[]
    result=checks.comparisons(ids,traces,hashes,flags)
    return result,flags


class TestHarbourPilot(unittest.TestCase):
    def test_prepare_without_capture(self):
        key,cfg,_,_=pilot155.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['count'],210)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(cfg['unity']),4)

    def test_cue_identity(self):
        poses=score.poses()
        keys={(r['id'],r['tick']) for r in poses}
        self.assertEqual(len(keys),len(poses))
        self.assertTrue(set(score.KEYS)<=keys)
        self.assertEqual(set(r['mode'] for r in poses),set(range(8)))
        self.assertEqual(len(score.CUES),54)
        for i,t in [(2,60),(57,0),(3,-1),(3,True),(3,61)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)
        with self.assertRaises(ValueError):
            score.expected(dict(score.pose(6,60),yaw=0))
        for i in (25,28,50,56):
            self.assertNotEqual(score.pose(i,29)['mode'],score.pose(i,30)['mode'])

    def test_guide_bounds(self):
        for i in score.CUES:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,face,_ in guide.layout(r,lang):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(52<=x+a<x+c<=1028,text)
                        self.assertTrue(0<=y+b<y+d<=150 or 930<=y+b<y+d<1080,text)
                        self.assertGreaterEqual(face.size*375/1080,13)
        for x,y,w,h in guide.TARGETS.values():
            self.assertTrue(33<=x-w<x+w<=1047)
            self.assertTrue(155<=y-h<y+h<=925)

    def test_rig_and_fixed_probes(self):
        self.assertEqual([score.pose(i,60)['yaw'] for i in (6,8)],[80,0])
        self.assertEqual([score.pose(i,60)['lift'] for i in (9,11)],[68,0])
        self.assertEqual([score.pose(i,60)['slide'] for i in (12,14)],[-155,0])
        for row in score.poses():
            if row['view']>=5:
                self.assertEqual([row[k] for k in ('yaw','lift','slide')],[0,0,0])
        self.assertEqual(len(score.POINTS),22)
        for j,p in enumerate(model.PROBES.values()):
            x,y,_=model.project(*p)
            self.assertEqual(list(score.POINTS[2*j:2*j+2]),[(x-4,round(y)),(x+4,round(y))])
        self.assertEqual(model.project(*model.LAMP)[:2],list(score.POINTS[20]))

    def test_readings(self):
        seq=[reading(r,j) for j,r in enumerate(score.poses())]
        report=model.report()
        for j,tr in enumerate(seq):
            _,flags=checks.assess(tr['pose'],j,tr,report)
            self.assertFalse(flags,(j,flags))
        result,issues=compare(seq)
        self.assertFalse(issues,issues)
        self.assertEqual(result['bloomOutside'],[31,0,31,0])
        self.assertEqual(result['contrastBeforeFocusCombined'][1],[62,192,62])

    def test_occlusion_and_probe_faults(self):
        for cue,key,index in [(20,'red',17),(26,'red',13),(38,'red',5),(38,'tags',4),
                              (38,'safe',10),(41,'top',7)]:
            tr=reading(score.pose(cue,60))
            if key=='safe':
                tr['safe'][1]+=70
                tr['safe'][10]-=70
                tr['pixels'][1]+=70
                tr['pixels'][2]-=70
            elif key=='top':
                tr[key][index]=140
            else:
                tr[key][index]=0
            self.assertTrue(checks.assess(tr['pose'],0,tr,model.report())[1],cue)

    def test_invisible_effect_rejected(self):
        seq=[reading(r,j) for j,r in enumerate(score.poses())]
        for i,k in ((41,8),(38,0),(47,12)):
            copy=deepcopy(seq)
            target=next(t for t in copy if t['pose']==score.pose(i,60))
            target['red'][k]=0
            self.assertTrue(compare(copy)[1],i)


if __name__=='__main__':
    unittest.main()
