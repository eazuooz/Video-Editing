import unittest
from base64 import b64encode
from copy import deepcopy

import checks157 as check
import guide157 as guide
import pilot157
import score157 as score


class TestChute(unittest.TestCase):
    def test_draft_and_input(self):
        key,proof,_,_=pilot157.prepare()
        self.assertEqual(len(key),16)
        self.assertTrue(153 <= proof['count'] <= 230)
        self.assertFalse(proof['gameplayIncluded'])

    def test_critical_pairs(self):
        frames={(p['view'],p['clock']) for p in score.poses()}
        for v,marks in [(4,(23,24,25,37)),(6,(40,41,42)),(13,(28,29)),(15,(91,92))]:
            self.assertTrue(all((v,t) in frames for t in marks))

    def test_threshold(self):
        self.assertFalse(score.expected(score.pose(39,60))['joined'])
        self.assertTrue(score.expected(score.pose(40,60))['joined'])
        self.assertFalse(score.expected(score.pose(45,60))['joined'])
        self.assertTrue(score.expected(score.pose(34,60))['glow'])
        self.assertFalse(score.expected(score.pose(35,0))['glow'])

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
        row=score.pose(40,60)
        s=score.expected(row)
        counts=[0]*32
        tr=dict(state=s,pose=row,frame=0,seconds=row['clock']/60,cx=0,cz=0,span=1080,elevation=24,
                orientation=1,parcels=2,left=[90]*32,right=[970]*32,top=[180]*32,bottom=[900]*32)
        for tag in (2,3,10,11):
            counts[tag]=5500
        for j in (0,1):
            counts[4+j]=15100
            counts[12+j]=300
            x=round(284+s['x'][j]*1.78)
            tr['left'][4+j]=x-70
            tr['right'][4+j]=x+69
        counts[22]=17500
        counts[0]=780*1024-sum(counts)
        tr['safe']=counts
        tr['pixels']=[counts[0]+1080**2-780*1024]+counts[1:]
        tr['probe']=b64encode(bytes([22]*5))
        self.assertFalse(check.assess(row,0,tr,score.model.report())[1])
        for field in ('probe','left','safe','top'):
            bad=deepcopy(tr)
            if field=='probe':
                bad[field]=b64encode(bytes([20]+[22]*4))
            elif field=='left':
                bad[field][5]+=7
            elif field=='top':
                bad[field][11]=147
            else:
                bad[field][5]-=1
                bad[field][0]+=1
            self.assertTrue(check.assess(row,0,bad,score.model.report())[1])

    def test_time_marks(self):
        for view in range(1,18):
            row=score.pose(view*3+1,60)
            self.assertEqual(score.expected(row),score.expected(score.pose(view*3+2,0)) if
                            view!=11 else dict(score.expected(score.pose(35,0)),glow=True))
