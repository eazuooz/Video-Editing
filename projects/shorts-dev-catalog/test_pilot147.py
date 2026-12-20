import unittest
from base64 import b64encode
from copy import deepcopy

import checks147 as check
import guide147 as guide
import pilot147
import score147 as score


class TestClocks(unittest.TestCase):
    def test_draft_and_input(self):
        key,proof,_,_=pilot147.prepare()
        self.assertEqual(len(key),16)
        self.assertTrue(153 <= proof['count'] <= 230)
        self.assertFalse(proof['gameplayIncluded'])

    def test_critical_pairs(self):
        frames = {(p['view'],p['clock']) for p in score.poses()}
        for view, times in [(7,[2,3]),(8,[32,33,62,63]),(13,[74,75]),
                            (14,[74,75,76]),(16,[119,120,179,180])]:
            self.assertTrue(all((view,f) in frames for f in times))

    def test_sample_clock_boundary(self):
        for i,t,want in [(41,60,[0,1]), (43,60,[0,1]), (44,60,[1,1]),
                         (49,60,[0,1]), (50,60,[1,1])]:
            self.assertEqual([s['hit'] for s in score.expected(score.pose(i,t))],want)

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
        # Synthetic tag counts exercise the reader only. No Unity record is written.
        row=score.pose(41,60)
        state=score.expected(row)
        counts=[0]*32
        lamps=[]
        tr=dict(state=state,pose=row,frame=0,seconds=1.25,cx=0,cz=0,span=1080,elevation=55,
                orientation=1,parcels=2,left=[0]*32,right=[0]*32,top=[500]*32,bottom=[400]*32)
        for j,tag in enumerate([2,10]):
            n=state[j]['ticks']
            lamps.extend([tag+2]*n+[tag+3]*(25-n))
            counts[tag:tag+8]=[5200,700,900*n,900*(25-n),5500,2000,5500,300]
            for k in (*range(tag,tag+8),18+j):
                tr['left'][k]=50
                tr['right'][k]=995
                tr['top'][k]=200+350*j
                tr['bottom'][k]=450+350*j
            tr['left'][tag]=72
            tr['left'][tag+6]=863
            counts[18+j]=state[j]['hit']*2000
            tr['right'][tag+5]=[546,862][j]
        counts[0]=780*1024-sum(counts)
        tr['safe']=counts
        tr['pixels']=[counts[0]+1080**2-780*1024]+counts[1:]
        tr['lamps']=b64encode(bytes(lamps))
        self.assertFalse(check.assess(row,0,tr,score.model.report())[1])
        for field in ('lamps','right','safe','top','overlap'):
            bad=deepcopy(tr)
            if field=='lamps':
                bad[field]=b64encode(bytes(50))
            elif field=='right':
                bad[field][7]+=4
            elif field=='top':
                bad[field][8]=501
            elif field=='overlap':
                bad['bottom'][8]=575
            else:
                bad[field][2]-=1
                bad[field][0]+=1
            self.assertTrue(check.assess(row,0,bad,score.model.report())[1])
