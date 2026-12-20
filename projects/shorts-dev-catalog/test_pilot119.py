"""Episode 119 CPU tests. All synthetic records stay in memory."""
import json
import unittest
from math import sin,cos,pi,hypot
from unittest.mock import patch

import numpy as np

import checks119 as qa
import guide119 as guide
import impact119
import pilot119 as job
import score119 as score


def v(x=0,y=0,z=0):
    return dict(x=x,y=y,z=z)


def piece(x=0,y=0,d=0,speed=0,rate=0):
    return dict(p=v(x,y),q=dict(**v(z=sin(d/2)),w=cos(d/2)),
                v=v(speed),w=v(z=rate),length=0)


class Plan(unittest.TestCase):
    def test_pinned(self):
        with patch.object(job.subprocess,'Popen',side_effect=AssertionError('engine launch')):
            key,cfg,settings,data = job.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(cfg['assets']),4)
        self.assertEqual(len(settings.splitlines()),2)
        self.assertEqual([json.loads(line) for line in data.splitlines()],list(score.pilot()))
        runs = json.loads(job.runs())
        self.assertEqual(dict(zip(runs['names'],runs['last'],strict=True)),score.TRIALS)
        self.assertEqual(len(runs['names']),18)
        self.assertEqual(cfg['hz'],120)
        self.assertEqual(cfg['count'],208)
        plan = job.read(job.plan)
        for i,e in enumerate(plan['experiments'],1):
            self.assertEqual(e['shot'],f'D{i}')
            self.assertEqual(e['cues'],[j for j,k in score.VIEWS.items() if k==i])

    def test_coverage(self):
        rows = list(score.pilot())
        order = [(r['id'],r['tick']) for r in rows]
        self.assertEqual(order,sorted(set(order)))
        self.assertLessEqual(set(guide.KEYS),set(order))
        self.assertEqual(set(score.VIEWS),set(range(4,66))-{43,44})
        self.assertEqual(set(score.CLOCK),set(score.VIEWS))
        self.assertEqual(set(score.VIEWS.values()),set(range(1,16)))
        for i in score.VIEWS:
            for tick in (0,30,60):
                self.assertIn((i,tick),order)
        self.assertEqual(score.pose(27,0)['right'],'bend')
        self.assertEqual(score.pose(50,0)['left'],'high')
        self.assertEqual(score.pose(50,0)['right'],'low')
        for i,t in [(1,0),(43,0),(66,0),(10,61),(10,-1),(10,1.)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_clock(self):
        for hit in (3,8,32):
            c = dict(carry=hit,stairs=33,levelBalls=32)
            for i in score.VIEWS:
                times = [score.resolve(score.pose(i,t),c) for t in range(61)]
                self.assertEqual(times,sorted(times))
            for i,t,want in [(7,60,0),(9,11,hit),(15,9,hit),(34,60,32),(39,60,33),
                             (40,0,33),(55,60,0),(58,0,0),(63,0,33),(65,60,600)]:
                self.assertEqual(score.resolve(score.pose(i,t),c),want)
        with self.assertRaises(ValueError):
            score.resolve(score.pose(8,60),dict(carry=1))
        with self.assertRaises(ValueError):
            score.resolve(dict(score.pose(54,60),right='zero'),{})

    def test_run_reach_and_toe_off(self):
        # Check the authored periodic gait against the lengths of the two links.
        for left in (0,1):
            x0 = None
            for frame in range(-101,181):
                k = (frame+1+left*36)%72
                u = k/44
                x = 58-k
                rise = 0
                if k<44:
                    x = -14+28*u*u*(3-2*u)-44*(2*u**3-3*u*u+u)
                    rise = .218*sin(pi*u)*(1+.38*cos(pi*u))
                if 44<k<72 or k==0:
                    if x0 is not None:
                        self.assertAlmostEqual(x+frame,x0)
                x0 = x+frame
                hip = .782+.032*cos(4*pi*frame/72-.6)
                self.assertLess(hypot(x*2.05/120,hip-.068-rise),.8)
                if not left and frame in (-1,0):
                    self.assertEqual(rise>0,frame==0)

    def test_titles(self):
        for a,b in (*guide.TITLES,('자유 상자  ·  위 25 cm','자유 상자  ·  아래 25 cm')):
            self.assertLessEqual(max(guide.font(35).getlength(s) for s in (a,b)),406)


class Measured(unittest.TestCase):
    def test_velocity(self):
        prev = dict(pieces=[piece(-.02,0,.04)])
        base = dict(pieces=[piece(0,0,.06)])
        after = dict(pieces=[piece(0,0,.06,2.4,2.4)])
        qa.continuity(base,prev,after,True)
        after['pieces'][0]['q'] = {k:-x for k,x in after['pieces'][0]['q'].items()}
        qa.continuity(base,prev,after,True)
        qa.continuity(base,prev,base,False)
        with self.assertRaises(ValueError):
            qa.continuity(base,prev,after,False)
        after['pieces'][0]['v'] = v(-2.4)
        with self.assertRaises(ValueError):
            qa.continuity(base,prev,after,True)
        p = dict(piece(1,1,pi/2),length=.4)
        np.testing.assert_allclose(qa.anchor(p),[1.2,1,0])

    def test_free_body(self):
        for key,height in score.IMPULSES.items():
            dl = impact119.impulse(height)['deltaL']
            a = dict(pieces=[piece()],momentum=v(),hits=[])
            b = dict(pieces=[piece(speed=.5)],momentum=v(z=dl),hits=[])
            result = qa.impulse(key,{0:a,1:b})
            self.assertAlmostEqual(result['deltaL'][2],-2*height)
            b['momentum'] = v(z=dl+.01)
            with self.assertRaises(ValueError):
                qa.impulse(key,{0:a,1:b})

    def test_first(self):
        frames = {-1:dict(hits=[dict(item=9)]),0:dict(hits=[]),1:dict(hits=[]),
                  2:dict(hits=[dict(item=9)]),4:dict(hits=[dict(item=12)])}
        self.assertEqual(qa.first(frames)[0],2)
        self.assertEqual(qa.first(frames,12)[0],4)
        self.assertIsNone(qa.first(frames,1))

    def test_matched_projection(self):
        row = score.pose(34,60)
        body = dict(pieces=[piece(.15,.066),piece(.45,.066)],hits=[dict(item=0,point=v(.15))])
        fall = dict(pieces=[piece(.15,.426),piece(.45,.426)],hits=[])
        archive = {k:{0:fall,32:body} for k in score.BALLS}
        cameras = []
        for j in range(4):
            cameras.append(dict(frame=0,id=34,tick=60,view=8,panel=j//2,column=j%2,time=32,
                                trial=row['right' if j%2 else 'left'],skin=False,background=j==1,
                                centre=v(.30),right=v(1),up=v(0,1),width=1.08,
                                ankle=[195,237],launch=[195,57],centres=[195,237,345,237],contacts=[195,270]))
        def verify(records):
            return qa.check_views(0,row,records,dict(levelBalls=32),archive)
        self.assertEqual(verify(cameras),32)
        for wrong in [dict(time=33),dict(trial='stepBalls'),dict(skin=True),dict(width=1.28),
                      dict(launch=[195,56]),dict(contacts=[195,267]),dict(centres=[195,235,345,237])]:
            with self.assertRaises(ValueError):
                verify([dict(cameras[0],**wrong),*cameras[1:]])

    def test_colour_mask(self):
        rgb = np.full((1080,1080,3),[11,30,49],np.uint8)
        rgb[540:,:540] = [88,137,145]
        rgb[:20,:30] = [188,129,75]
        rgb[-30:,-30:] = [101,221,207]
        self.assertEqual(qa.coverage(rgb),[600,0,0,900])


if __name__=='__main__':
    unittest.main()
