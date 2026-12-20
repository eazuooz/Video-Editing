"""No editor, capture, staging or media. Real model, projections and synthetic masks."""
from copy import deepcopy
import json
from math import hypot
import unittest
from unittest.mock import patch

import pilot132 as pilot
import checks132 as checks
import guide132 as guide
import score132 as score
import turns132 as model
from series import P, read


def synthetic(row,i):
    # Only coverage is synthetic. C# must supply its own event and pose records.
    d=checks.expected(row)
    lanes=checks.lanes(row)
    safe=[0]*80
    if lanes:
        for j in range(len(lanes)):
            safe[75+j]=20000
        safe[78]=1200
    else:
        for j in range(2,9):
            safe[j]=2600
        for n in range(8):
            safe[16+n]=1240
            safe[40+n]=5400
            if d['permits']&(1<<n):
                safe[24+n]=620
            if d['contacts']&(1<<n):
                safe[32+n]=310
        for j,owner in enumerate(score.meter(row)):
            safe[j+(48 if owner>=0 else 57 if owner==-1 else 66)]=4700
    safe[1]=1024*780-sum(safe)
    pixels=safe.copy()
    pixels[1]+=1080**2-1024*780
    return dict(pose=row,frame=i,drill=d,orientation=-1,chart=score.chart(row['view']),
                lanes=lanes,pixels=pixels,safe=safe)


class Arena(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(pilot.plan)
        cls.rows=score.poses()
        cls.model=model.report()

    def test_evidence_and_read_only_preparation(self):
        with patch('native_square.capture',side_effect=AssertionError('No engine')), \
                patch('native_square.write_once',side_effect=AssertionError('No writing')):
            key,cfg,settings,data=pilot.prepare()
        self.assertEqual(self.model,read(P/self.plan['candidateFile'])['experiment']['results'])
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['count'],len(self.rows))
        self.assertEqual([json.loads(row) for row in data.splitlines()],self.rows)
        self.assertTrue(settings.decode().endswith('/LightPillarC_1.fbx\n'))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertTrue(all(not g['confirmed'] for g in self.plan['gameCandidates'].values()))
        self.assertEqual(len(self.plan['lines']),66)
        self.assertEqual(set(score.VIEWS),set(range(1,67))-{1,2,22,23})
        with patch.object(pilot,'PLAN','stale'),self.assertRaises(AssertionError):
            pilot.prepare()

    def test_pilot_covers_views_critical_handoffs_and_every_native_badge(self):
        self.assertEqual(len(self.rows),len({(p['id'],p['tick']) for p in self.rows}))
        self.assertEqual(set(score.VIEWS.values()),set(range(1,19)))
        shots={(p['id'],p['tick']):p['clock'] for p in self.rows}
        self.assertTrue(set(score.KEYS)<=shots.keys())
        for key,clk in [((13,60),59),((14,60),60),((19,60),419),((20,60),420),
                        ((21,60),480),((61,55),23),((61,60),24),((65,60),54)]:
            self.assertEqual(shots[key],clk)
        for i in score.VIEWS:
            times=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(times,sorted(times))
            self.assertEqual((times[0],times[-1]),score.TIMES[i])
            for t in range(61):
                row=score.pose(i,t)
                d=checks.expected(row)
                if score.chart(row['view']):
                    continue
                points=list(zip(d['badgeX'],d['badgeY']))
                for j,(x,y) in enumerate(points):
                    self.assertTrue(56<=x<810 and 178<=y<780)
                    for a,b in points[:j]:
                        self.assertGreater(hypot(x-a,y-b),56)
                    if d['contacts']&(1<<j):
                        for a,b in points:
                            self.assertGreater(hypot(d['padX'][j]-a,d['padY'][j]-b),39)
        for i,t in [(1,30),(30,61),(66,-1),(True,0),(3,True)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_captions_ko_en_stay_outside_the_motion(self):
        for i in score.VIEWS:
            for tick in range(61):
                row=score.pose(i,tick)
                for lang in ('ko','en'):
                    labels=guide.layout(row,lang)
                    for j,(text,x,y,face,_) in enumerate(labels):
                        a,b,c,d=face.getbbox(text)
                        self.assertTrue(text and x+a>=42 and x+c<=1038 and face.size>=38)
                        self.assertTrue(0<=y+b<y+d<=150 if j<2 else 930<=y+b<y+d<=1080)
        self.assertIn('125',guide.clockline(score.pose(7,60),'ko'))
        self.assertIn('7 seconds',guide.titles(score.pose(20,60),'en')[1])

    def test_contacts_not_scored_repeatedly_and_interruption(self):
        def take(i,t):
            return checks.expected(score.pose(i,t))
        self.assertEqual((take(7,60)['contacts'],take(7,60)['points']),(255,125))
        self.assertEqual(take(13,0)['permits'],1)
        during=take(13,5)
        self.assertEqual((during['points'],during['contacts'],during['permits']),(0,1,1))
        self.assertEqual((take(14,60)['grants'],take(14,60)['releases']),(2,1))
        self.assertEqual((take(26,60)['points'],take(29,60)['points']),(30,75))
        before=take(61,55)
        stop=take(61,60)
        self.assertEqual((before['permits'],stop['permits'],stop['hits']),(1,2,0))
        self.assertGreater(stop['tipZ'][0],before['tipZ'][0])
        self.assertGreater(stop['tipZ'][0],model.PAD)
        self.assertEqual((take(65,60)['hits'],take(65,60)['total']),(2,10))

    def test_preview_slots_are_not_borrowed_or_scored(self):
        for i,preview in ((33,[-2]*2+[-1]*5),(34,[-3]*5+[-1]*2)):
            row=score.pose(i,30)
            self.assertEqual(score.meter(row),preview)
            d=checks.expected(row)
            self.assertEqual((d['spent'],d['points'],d['permits']),(0,0,0))
            self.assertEqual(d['cells'],[-1]*7)
        self.assertEqual(score.meter(score.pose(39,60)),[0]*5+[1]*2)
        self.assertEqual(score.meter(score.pose(40,60)),[2]*2+[3]*5)
        self.assertEqual(score.meter(score.pose(46,60)),[1]*2+[2]*2+[-1])

    def test_equal_scales_and_exact_end_of_recovery(self):
        first=checks.lanes(score.pose(31,30))
        self.assertEqual([l['length'] for l in first],[240,600])
        self.assertEqual([l['times'][:l['count']] for l in first],[[30]*3,[30]*3])
        self.assertEqual([l['length'] for l in checks.lanes(score.pose(52,30))],[216,336,432])
        for key,want in [((54,60),[0,0,1]),((55,60),[0,1,1]),((56,60),[1,1,1])]:
            self.assertEqual([l['done'] for l in checks.lanes(score.pose(*key))],want)
        final=checks.lanes(score.pose(57,30))
        self.assertTrue(all(l['length']==600 and l['points']==125 for l in final))
        self.assertEqual([max(l['times']) for l in final],[330,210,150])

    def test_full_trace_schema_and_flags(self):
        traces=[]
        ids={}
        hashes={}
        flags=[]
        for i,row in enumerate(self.rows):
            record=synthetic(row,i)
            traces.append(record)
            ids[row['id'],row['tick']]=i
            hashes[f'{i:05}.png']=str(i)
            probe,issues=checks.assess(row,i,record,self.model)
            self.assertEqual(probe['clock'],row['clock'])
            flags.extend(issues)
        comparison=checks.comparisons(ids,traces,hashes,flags)
        self.assertEqual(flags,[])
        self.assertEqual(comparison['twoSeconds'],[45,70,90])
        hashes[f"{ids[13,60]:05}.png"]=hashes[f"{ids[14,60]:05}.png"]
        checks.comparisons(ids,traces,hashes,flags)
        self.assertIn('handoff',flags[0])

    def test_reject_bad_camera_contact_slots_and_masks(self):
        row=score.pose(38,60)
        record=synthetic(row,0)
        for field,value in [('spent',6),('permits',1),('contacts',1),('arms',[1.3]*8),
                            ('badgeX',[0]*8),('tipX',[float('nan')]*8),('cells',[0]*7)]:
            changed=deepcopy(record)
            changed['drill'][field]=value
            with self.assertRaises(ValueError):
                checks.assess(row,0,changed,self.model)
        for tag in (2,3,16,24,32,40,48):
            changed=deepcopy(record)
            for arr in ('pixels','safe'):
                changed[arr][1]+=changed[arr][tag]
                changed[arr][tag]=0
            with self.subTest(tag=tag):
                self.assertTrue(checks.assess(row,0,changed,self.model)[1])
        record['safe'][0]+=2
        with self.assertRaises(ValueError):
            checks.assess(row,0,record,self.model)
        board=score.pose(52,30)
        trace=synthetic(board,0)
        trace['lanes'][0]['points']=70
        with self.assertRaises(ValueError):
            checks.assess(board,0,trace,self.model)


if __name__=='__main__':
    unittest.main()
