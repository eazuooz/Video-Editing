import unittest
from base64 import b64encode
from copy import deepcopy

import checks161 as check
import guide161 as guide
import pilot161
import score161 as score


class TestBookshop(unittest.TestCase):
    def test_draft_and_input(self):
        key,proof,_,_=pilot161.prepare()
        self.assertEqual(len(key),16)
        self.assertTrue(153 <= proof['count'] <= 230)
        self.assertFalse(proof['gameplayIncluded'])

    def test_matching_track(self):
        for tick in range(61):
            for i in range(27,30):
                left=score.expected(score.pose(i,tick))
                right=score.expected(score.pose(i+3,tick))
                self.assertEqual(left['reader'],right['reader'])
                self.assertEqual(right['reader'][:2],right['centre'])
                self.assertEqual(left['centre'],[300.,540.])

    def test_threshold(self):
        for cue in (20,23,26):
            state=score.expected(score.pose(cue,60))
            self.assertEqual(check.rays(state)[2:4],bytes([3,2]))
        for i in score.VIEWS:
            for tick in range(61):
                self.assertEqual(len(check.rays(score.expected(score.pose(i,tick)))),5)
        for i,expected in [(29,2),(32,4),(49,5),(50,4)]:
            self.assertEqual(check.rays(score.expected(score.pose(i,60)))[0],expected)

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
        row=score.pose(31,4)
        with self.assertRaises(ValueError):
            check.expected(dict(row, clock=row["clock"]+1))
        for cue,t in ((2,0),(54,60),(3,61),(3,.5)):
            with self.assertRaises(ValueError):
                score.pose(cue,t)

    def test_readback_faults(self):
        row=score.pose(20,60)
        s=dict(x=0,y=0,z=6,cx=0,cy=0,radius=120,mode=3)
        counts=[0]*32
        tr=dict(state=s,pose=row,frame=0,seconds=1,cx=0,cz=0,span=1080,elevation=0,
                orientation=1,parcels=2,left=[90]*32,right=[970]*32,top=[180]*32,bottom=[900]*32)
        for tag in (3,4,6,8,9):
            counts[tag]=6500
        counts[2]=416000
        counts[1]=780*1024-sum(counts)
        tr['safe']=counts
        tr['pixels']=counts[:]
        tr['pixels'][1]+=1080**2-780*1024
        tr['probe']=b64encode(bytes([4,3,3,2,2]))
        self.assertFalse(check.assess(row,0,tr,score.model.report())[1])
        for field in ('probe','left','safe','top'):
            bad=deepcopy(tr)
            if field=='probe':
                bad[field]=b64encode(bytes([4,1,1,2,2]))
            elif field=='left':
                bad[field][3]=26
            elif field=='top':
                bad[field][9]=147
            else:
                bad[field][4]-=1
                bad[field][1]+=1
            self.assertTrue(check.assess(row,0,bad,score.model.report())[1])
