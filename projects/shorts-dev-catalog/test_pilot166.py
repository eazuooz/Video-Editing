import unittest
from base64 import b64encode
from copy import deepcopy

import checks166 as check
import guide166 as guide
import pilot166
import score166 as score


class TestDance(unittest.TestCase):
    def test_draft_and_input(self):
        key,proof,_,_=pilot166.prepare()
        self.assertEqual(len(key),16)
        self.assertTrue(153 <= proof['count'] <= 330)
        self.assertFalse(proof['gameplayIncluded'])

    def test_pose_comparisons(self):
        rows=score.poses()
        for v in (9,15):
            moments={score.expected(r)[1]['moment'] for r in rows if r['view']==v}
            self.assertEqual(moments,set(range(0,120,10)))
        for t,winner in [(30,0),(45,1)]:
            row=next(r for r in rows if r['view']==14 and r['clock']==t)
            hands=[panel['hands'][1][1] for panel in score.expected(row)]
            self.assertGreater(hands[winner],hands[1-winner])
        for r in rows:
            a,b=score.expected(r)
            if r['view'] in (1,10,11):
                self.assertEqual(a['hands'],b['hands'])
                self.assertNotEqual(a['berry'],b['berry'])
            if r['view']==12:
                self.assertNotEqual(a['mitt'],b['mitt'])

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
            check.expected(dict(row, clock=row["clock"]+1))
        for cue,t in ((2,0),(54,60),(3,61),(3,.5)):
            with self.assertRaises(ValueError):
                score.pose(cue,t)

    def test_readback_faults(self):
        row=score.pose(30,60)
        panels=score.expected(row)
        for p in panels:
            p['hands']=[dict(zip('xyz',v))for v in p['hands']]
        counts=[0]*32
        tr=dict(state=dict(panels=panels),pose=row,frame=0,seconds=row['clock']/60,
                cx=0,cz=0,span=1080,elevation=0,orientation=1,parcels=2,
                left=[90]*32,right=[970]*32,top=[180]*32,bottom=[900]*32)
        for tag in (2,3,4,5,6,7,12,13,14,15,16,17,20,21):
            counts[tag]=5500
        counts[0]=780*1024-sum(counts)
        tr['safe']=counts
        tr['pixels']=[counts[0]+1080**2-780*1024]+counts[1:]
        tr['probe']=b64encode(bytes([4,5,14,15]))
        self.assertFalse(check.assess(row,0,tr,score.model.report())[1])
        for field in ('probe','left','safe','top'):
            bad=deepcopy(tr)
            if field=='probe':
                bad[field]=b64encode(bytes([4,4,14,15]))
            elif field=='left':
                bad[field][5]=27
            elif field=='top':
                bad[field][16]=147
            else:
                bad[field][5]-=1
                bad[field][0]+=1
            self.assertTrue(check.assess(row,0,bad,score.model.report())[1])

    def test_safe_clocks(self):
        with self.assertRaises(ValueError):
            score.expected(dict(score.pose(3,0),view=5))
        self.assertTrue(all(0<=a['moment']<=120 for r in score.poses()for a in score.expected(r)))
