"""Read-only CPU contracts. Synthetic telemetry is never written or accepted as a capture."""
import json
import math
import unittest
from unittest.mock import patch

import checks123 as qa
import guide123
import passage123 as lab
import pilot123
import score123 as score


def v(x,y):
    return dict(x=x,y=y)


class PassagePilot(unittest.TestCase):
    def test_pinned_plan(self):
        with patch.object(pilot123.subprocess,'Popen',side_effect=AssertionError('No external job')):
            key,cfg,settings,data = pilot123.prepare()
        self.assertEqual(len(key),16)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(settings.splitlines()),1)
        self.assertEqual(len(cfg['unity']),3)
        self.assertEqual(json.loads(pilot123.route_map()),score.fixture())
        rows = list(score.pilot())
        clock = [(r['id'],r['tick']) for r in rows]
        self.assertEqual(len(rows),cfg['count'])
        self.assertEqual(data.count(b'\n'),len(rows))
        self.assertEqual(clock,sorted(set(clock)))
        self.assertEqual(set(i for i,t in clock),set(range(5,69))-{61,62,63})
        self.assertLessEqual(set(guide123.KEYS),set(clock))
        self.assertEqual(len(set(guide123.KEYS)),36)
        spec = pilot123.read(pilot123.plan)
        for j,e in enumerate(spec['experiments'],1):
            self.assertEqual(e['cues'],[i for i,vw in score.VIEWS.items() if vw==j])

    def test_full_cue_bounds(self):
        for i in score.VIEWS:
            for t in range(61):
                s = score.scene(i,t)
                qa.audit(s)
                self.assertLessEqual(s['arc'],score.LENGTH[s['route']]+1e-6)
                self.assertGreaterEqual(s['arc'],0)
                for p in (s['x'],s['z'],s['heading'],s['distance']):
                    self.assertTrue(math.isfinite(p))
        for i,t in [(4,1),(62,1),(42,61),(68,-1)]:
            with self.assertRaises(ValueError):
                score.scene(i,t)

    def test_grid_and_clear_routes(self):
        self.assertEqual(score.COST[:3],[(0,16),(1,15),(1,15)])
        self.assertEqual(score.COST[-1],(22,0))
        totals = [a+b for a,b in score.COST]
        self.assertEqual(sorted(totals),totals)
        self.assertEqual(score.scene(28,60)['seen'],65)
        self.assertEqual(score.scene(29,60)['seen'],5)
        diagram = score.scene(26,60)
        edges = [p for p in diagram['items'] if p['kind']=='ray']
        self.assertEqual(len(edges),8)
        for j,edge in enumerate(edges[::2]):
            self.assertEqual((edge['u'],edge['v']),score.MID[1+j])
        edges[0]['u'],edges[0]['v']=40,45
        with self.assertRaises(ValueError):
            qa.audit(diagram)
        a = score.scene(60,60)
        self.assertEqual({o['group'] for o in a['items'] if o['kind']=='trail'},{1,3})
        self.assertEqual([lab.clearance(score.ROUTES[k]) for k in ('grid','safe')],[5,4])
        self.assertAlmostEqual(score.LENGTH['safe']/10,17.642506,places=5)
        bad = next(o for o in a['items'] if o['kind']=='turn')
        bad['v']+=1
        with self.assertRaises(ValueError):
            qa.audit(a)

    def test_moving_aperture(self):
        sequence = [score.scene(i,t) for i in (39,40,41,42) for t in range(61)]
        gaps = [s['gap'] for s in sequence]
        self.assertEqual(gaps,sorted(gaps,reverse=True))
        self.assertTrue(all(s['gap']>0 for s in sequence if s['view']==11))
        self.assertAlmostEqual(score.scene(41,60)['gap'],2)
        self.assertEqual([score.scene(42,t)['state'] for t in (9,10,11)],['open','touch','closed'])
        self.assertAlmostEqual(score.scene(42,10)['section'],300/7)
        self.assertLess(score.scene(42,11)['section'],50)
        for s in sequence:
            x=s['section']
            low=15+35*(x-15)/15
            c = dict(section=x,lo=35/15,hi=65/(x-15),gap=80-low,state=s['state'],
                     apex=v(15,15),low=v(x,low),high=v(x,80))
            qa.cone(s,c)
        with self.assertRaises(ValueError):
            qa.cone(sequence[-1],dict(c,state='open'))
        anchor = dict(state='pivot',apex=v(30,50),low=v(50,50),high=v(50,80),lo=0,hi=1.5,gap=30)
        qa.cone(score.scene(44,0),anchor)
        with self.assertRaises(ValueError):
            qa.cone(score.scene(44,0),dict(anchor,apex=v(15,15)))

    def test_disk_and_line_times(self):
        vals = []
        for name,path in score.ROUTES.items():
            m = lab.metrics(path)
            hit = dict(firstCentre=-1,firstBody=-1)
            if name=='point':
                hit = dict(firstCentre=math.hypot(15,35),firstBody=math.hypot(12,28),
                           body=v(27,43),point=v(30,50))
            elif name=='direct':
                hit = dict(firstCentre=math.hypot(15,75/11),firstBody=math.hypot(12,60/11),
                           body=v(27,15+60/11),point=v(30,15+75/11))
            vals.append(dict(name=name,length=m['metres']*10,turns=m['turns'],angle=m['angle'],
                             minimum=lab.clearance(path),**hit))
        readings = dict(routes=vals,width=140,height=80,radius=3)
        a = qa.metrics(readings)
        self.assertEqual(a['safe']['freeCm'],10)
        self.assertEqual(a['grid']['freeCm'],20)
        self.assertEqual(a['point']['freeCm'],-30)
        p = next(r for r in vals if r['name']=='point')
        p['body']=v(30,50)
        with self.assertRaises(ValueError):
            qa.metrics(readings)
        self.assertGreater(score.scene(46,59)['distance'],3)
        self.assertAlmostEqual(score.scene(46,60)['distance'],3)
        self.assertLess(score.scene(47,1)['distance'],3)
        self.assertAlmostEqual(score.scene(48,60)['distance'],0)
        self.assertAlmostEqual(score.scene(55,60)['distance'],4)

    def test_stop_then_turn(self):
        phases = score.PHASES
        self.assertEqual([d['phase'] for d in phases],['move','turn']*4+['move'])
        ticks = [score.drive_tick(t) for t in range(61)]
        self.assertEqual(sorted(set(ticks)),ticks)
        sampled = {r['clock'] for r in score.pilot() if r['id'] in (67,68)}
        self.assertTrue({d['end'] for d in phases}<=sampled)
        top = phases[-1]['end']
        last = 0
        for t in range(top+1):
            m = score.motion(t)
            self.assertGreaterEqual(m['arc'],last-1e-6)
            self.assertLessEqual(m['speed'],17.)
            self.assertLessEqual(abs(m['rate']),135.)
            self.assertEqual(m['rate']*m['speed'],0.)
            last=m['arc']
        for d in phases:
            m = score.motion(d['end'])
            self.assertEqual((m['speed'],m['rate']),(0.,0.))
        self.assertAlmostEqual(last,score.LENGTH['safe'])
        self.assertTrue(qa.near((score.scene(68,60)['x'],score.scene(68,60)['z']),lab.END))

    def test_lens_and_brush(self):
        s = score.scene(5,30)
        footprints = [dict(x=x,z=z,u=x+10,v=z+10) for a,b,c,d in lab.WALLS
                      for x in range(a,c,10) for z in range(b,d,10)]
        lens = dict(panel=0,id=5,frame=0,tick=30,view=1,lit=0,visits=0,area=0,triangles=4000,
                    centre=dict(x=70,y=0,z=40),right=dict(x=1,y=0,z=0),up=dict(x=0,y=0,z=1),
                    width=184,height=6,radius=3,crates=20,reach=2.8,features=[],pixels=[],
                    position=v(15,15),wall=v(0,15),distance=15,brush=v(15,16.795),
                    footprints=footprints,aperture=dict(state='none'))
        lens['centrePixel']=v(*qa.projected(lens,(15,15)))
        lens['wallPixel']=v(*qa.projected(lens,(0,15)))
        self.assertEqual(qa.measure(0,s,0,lens)['centreCm'],150)
        for bad in [dict(reach=3.01),dict(radius=3.1),dict(brush=v(15,15)),dict(width=180),
                    dict(wall=v(16,15)),dict(centrePixel=v(0,0)),dict(footprints=footprints[:-1])]:
            with self.assertRaises(ValueError):
                qa.measure(0,s,0,dict(lens,**bad))


if __name__=='__main__':
    unittest.main()
