import unittest
from base64 import b64encode
from copy import deepcopy

import checks152 as check
import guide152 as guide
import pilot152
import score152 as score


class TestDocks(unittest.TestCase):
    def test_draft_and_input(self):
        key,proof,_,_=pilot152.prepare()
        self.assertEqual(len(key),16)
        self.assertTrue(153 <= proof['count'] <= 230)
        self.assertFalse(proof['gameplayIncluded'])

    def test_critical_pairs(self):
        frames = {(p['view'],p['clock']) for p in score.poses()}
        for view in (3,4,14,15):
            self.assertTrue(all((view,f) in frames for f in [45,46,89,90,100,101,160]))

    def test_crossed(self):
        for cue,lifts in [(5,[60,0]),(44,[60,60]),(47,[0,60]),(50,[60,60]),(53,[0,0])]:
            self.assertEqual(score.expected(score.pose(cue,60))['lifts'],lifts)

    def test_timing_and_labels(self):
        for cue in score.VIEWS:
            frames=[score.pose(cue,t) for t in range(61)]
            clocks=[s['clock'] for s in frames]
            self.assertEqual(clocks, sorted(clocks))
            for row in frames:
                for lang in ('ko','en'):
                    for text,x,y,face,_ in guide.layout(row,lang):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(x+a>=50 and x+c<=1030)
                        self.assertTrue(0<=y+b<y+d<=150 or 930<=y+b<y+d<=1080)

    def test_reject_edited_sample(self):
        row=score.pose(13,4)
        with self.assertRaises(ValueError):
            check.expected(dict(row, clock=60))
        for cue,t in ((2,0),(54,60),(3,61),(3,.5)):
            with self.assertRaises(ValueError):
                score.pose(cue,t)

    def test_readback_faults(self):
        row=score.pose(44,60)
        state=score.expected(row)
        counts=[0]*32
        tr=dict(state=state,pose=row,frame=0,seconds=3,cx=0,cz=0,span=1080,elevation=55,
                orientation=1,parcels=2,left=[100]*32,right=[990]*32,top=[210]*32,bottom=[800]*32)
        for j,code in enumerate(state['tiles']):
            if code:
                counts[2+j]=2000
                tr['left'][2+j]=116+150*(j%3)
                tr['right'][2+j]=176+150*(j%3)
        counts[11]=5500
        counts[24]=3000
        for lane,tag in enumerate((12,18)):
            counts[tag:tag+5]=[4400,0,13000,3200,5200]
            tr['bottom'][tag]=310
            tr['top'][tag+2]=370
            tr['top'][tag+3]=381-5*lane
            tr['bottom'][tag+2]=520
            tr['top'][tag+4]=610
        counts[0]=780*1024-sum(counts)
        tr['safe']=counts
        tr['pixels']=[counts[0]+1080**2-780*1024]+counts[1:]
        tr['lamps']=b64encode(bytes([12,18]))
        self.assertFalse(check.assess(row,0,tr,score.model.report())[1])
        for field in ('lamps','left','safe','top','overlap'):
            bad=deepcopy(tr)
            if field=='lamps':
                bad[field]=b64encode(bytes([13,18]))
            elif field=='left':
                bad[field][5]+=6
            elif field=='top':
                bad[field][15]+=5
            elif field=='overlap':
                bad['bottom'][14]=619
            else:
                bad[field][5]-=1
                bad[field][0]+=1
            self.assertTrue(check.assess(row,0,bad,score.model.report())[1])
