"""CPU-only tests. No image production, Unity startup or activation of a job."""
import json
from functools import lru_cache
from math import radians
import unittest

import checks133 as checks
import guide133 as guide
import pilot133 as pilot
import score133 as score
import wait133 as model


def end(i):
    return score.expected(score.pose(i,60))


class Timing(unittest.TestCase):
    def test_invalid_inputs(self):
        for i,t in ((1,0),(2,60),(51,30),(52,0),(False,32),(4,True),(4,-1),(4,61),(4,1.5)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        with self.assertRaises(ValueError):
            score.expected(dict(score.pose(12,60),first=30))

    def test_all_ticks_and_held_edges(self):
        for i,v in score.VIEWS.items():
            poses=[score.pose(i,t) for t in range(61)]
            field='tested' if v in score.CHARTS else 'clock'
            a,b=score.SCENES[v][1][i%3:i%3+2]
            ticks=[p[field] for p in poses]
            self.assertEqual(ticks,sorted(ticks))
            self.assertEqual(set(ticks),set(range(a,b+1)))
            self.assertTrue(all(t==a for t in ticks[:9]))
            self.assertTrue(all(t==b for t in ticks[-9:]))
            if i%3!=2 or i==35:
                self.assertEqual(score.expected(poses[-1]),score.expected(score.pose(i+1,0)))
            for p in poses:
                taps=[p[t] for t in ('first','second') if p[t]>=0]
                run=model.schedule(taps,keep=p['keep'],start=p['start'],slots=p['slots'])
                self.assertEqual(run,model.trial(score.name(p)))
                self.assertEqual(score.frame(p),model.frame(run,p['clock']))

    def test_capture_boundaries(self):
        rows=score.poses()
        self.assertEqual(len(rows),len({(p['id'],p['tick']) for p in rows}))
        self.assertEqual(len(score.KEYS),48)
        for i,v in score.VIEWS.items():
            ticks={p['tick'] for p in rows if p['id']==i}
            self.assertTrue({0,60}.issubset(ticks))
        def values(v):
            return {p['clock'] for p in rows if p['view']==v}
        for v in score.CHARTS:
            self.assertEqual(values(v),{48})
            self.assertEqual({p['tested'] for p in rows if p['view']==v},set(range(9)))
        self.assertTrue({0,12,23,24,26,28,30,31,32}.issubset(values(1)))
        self.assertTrue({27,28,30,31,32}.issubset(values(11)))
        self.assertTrue({32,40,47,48,56,63,64}.issubset(values(12)))
        self.assertTrue({31,32,35,36,40,48,64}.issubset(values(14)))
        self.assertTrue({26,27,28,32}.issubset(values(15)))

    def test_release_and_dispatch_are_different_events(self):
        self.assertEqual((end(3)['released'],end(3)['ready']),(1,0))
        self.assertEqual((end(4)['gripOpen'],end(4)['stowed']),(1.,0))
        self.assertEqual((end(5)['stowed'],end(5)['ready']),(1,1))
        self.assertEqual((end(6)['pressed'],end(6)['rejected']),(0,1))
        self.assertEqual((end(8)['lane'],end(10)['started'],end(11)['lane']),(0,1,1))
        self.assertEqual((end(12)['pending'],end(13)['started']),([0,-1],0))
        self.assertEqual((end(25)['left'],end(26)['expired']),([0,-1],0))
        self.assertEqual((end(28)['expired'],end(28)['started']),(-1,0))
        self.assertEqual((end(30)['left'],end(31)['started']),([32,-1],0))

    def test_two_requests(self):
        self.assertEqual(end(34)['pending'],[0,1])
        self.assertEqual(end(35)['pending'],[1,-1])
        self.assertEqual((end(37)['arrived'],end(37)['started'],end(37)['pressed']),(0,1,-1))
        self.assertEqual((end(39)['rejected'],end(39)['pending']),(2,[0,-1]))
        self.assertEqual((end(43)['expired'],end(43)['active']),(1,0))
        self.assertEqual([end(i)['lane'] for i in (38,41,44)],[2,1,1])

    def test_gate_and_expiry(self):
        self.assertEqual((end(45)['gateOpen'],end(45)['rejected']),(0,3))
        self.assertEqual((end(46)['gateOpen'],end(46)['pending']),(1,[-1,-1]))
        self.assertEqual((end(48)['gateOpen'],end(48)['pending']),(1,[0,-1]))
        self.assertEqual([end(i)['lane'] for i in (47,50)],[0,1])
        self.assertEqual(end(26)['rejected'],0)

    def test_eight_choices_count_first_start_only(self):
        self.assertEqual(end(17)['launches'],[-1]*7+[32])
        self.assertEqual(end(20)['launches'],[-1]*4+[32,33,34,32])
        self.assertEqual(end(23)['launches'],[-1]*3+[32]*5)
        for p in score.poses():
            if p['view'] in score.CHARTS:
                a=score.table(p)
                self.assertEqual(a.count(-2),8-p['tested'])
                self.assertEqual(p['first'],29)
                self.assertEqual((a[4]==32 if p['tested']>4 else None),
                                 (score.frame(p)['lane']==1 if p['tested']>4 else None))


@lru_cache(None)
def rect(text,x,y,size):
    l,t,r,b=guide.font(size).getbbox(text)
    return x+l,y+t,x+r,y+b


class Phone(unittest.TestCase):
    def test_projection_and_contact(self):
        for p in score.poses():
            s=checks.expected(p)
            k=p['clock']
            self.assertAlmostEqual(s['body'][1],model.RADIUS)
            self.assertAlmostEqual(s['body'][0],-model.RADIUS*radians(s['wheelDegrees']))
            self.assertEqual(s['onBelt'],int(k>=24))
            bx,by,bz=s['box']
            if k<=24:
                self.assertAlmostEqual(s['grips'][3]-.025,bx+.19)
                self.assertAlmostEqual(s['grips'][4],by)
            if k>=24:
                self.assertAlmostEqual(by-.15,model.BELT_Y)
                self.assertAlmostEqual(bz,.32+(k-24)*.008)
            for x in (-.19,.19):
                for y in (by-.15,by+.15):
                    for z in (bz-.17,bz+.17):
                        px,py=checks.project(x,y,z)
                        self.assertTrue(28<px<1052 and 150<py<525)
        self.assertEqual([round(checks.project(x,0,0)[0]) for x in (0,1.2,2.4)],[252,540,828])

    def test_both_languages_all_cue_phases(self):
        for i in score.VIEWS:
            for t in range(61):
                p=score.pose(i,t)
                for lang in ('ko','en'):
                    labels=guide.layout(p,lang)
                    intervals=[]
                    for j,(text,x,y,face,color) in enumerate(labels):
                        self.assertGreaterEqual(face.size,38)
                        l,top,r,b=rect(text,x,y,face.size)
                        self.assertTrue(28<=l<r<=1052,(text,l,r))
                        band=(0,150) if j<2 else (930,1080) if j==2 else (857,930)
                        self.assertTrue(band[0]<=top<b<=band[1],(text,top,b,band))
                        for a,c,d,e in intervals:
                            self.assertTrue(r<=a or d<=l or top>=e or c>=b,text)
                        intervals.append((l,top,r,b))

    def test_meaning(self):
        for i,ko,en in ((19,'노란 시계','Yellow clocks'),(26,'기한','Expired'),(37,'동시에','Arrive'),
                        (39,'거절','rejected'),(43,'만료','expires'),(45,'접수 전','Too early')):
            for lang,word in (('ko',ko),('en',en)):
                self.assertIn(word,guide.titles(score.pose(i,60),lang)[1])

    def test_detect_state_drift(self):
        expected=end(37)
        for key,value in [('pending',[1,-1]),('arrived',1),('wheelDegrees',0),('started',True)]:
            with self.assertRaises(AssertionError):
                checks.compare(dict(expected,**{key:value}),expected)
        checks.compare(40.0,checks.VIEW[3])


class Preflight(unittest.TestCase):
    def test_title_and_two_distinct_inputs(self):
        plan=pilot.read(pilot.plan)
        title=plan['title']
        self.assertLessEqual(len(title),100)
        self.assertIn('이유는?',title.split(' #')[0])
        self.assertEqual(title.count('#'),5)
        self.assertEqual(len(set(title.split()[-5:])),5)
        cue=next(r for r in plan['lines'] if r['id']==39)
        self.assertIn('세 칸 간격',cue['ko'])
        self.assertIn('three ticks apart',cue['en'])
        for i in (33,39,42):
            row=score.pose(i,60)
            self.assertEqual((row['first'],row['second']),(28,31))

    def test_bound_inputs_and_no_game(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['source'],'B87')
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        self.assertEqual([json.loads(t) for t in data.splitlines()],score.poses())
        self.assertEqual(cfg['count'],len(score.poses()))
        self.assertEqual(cfg['score'],pilot.digest(data))


if __name__=='__main__':
    unittest.main()
