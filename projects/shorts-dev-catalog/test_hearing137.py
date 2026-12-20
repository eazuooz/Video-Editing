"""Repeatable hearing experiments. No engine, assets, audio or filesystem."""
import json
from math import cos, dist, hypot, radians, sin
import unittest
from unittest.mock import patch

import hearing137 as h


def xz(obj):
    return (obj['x'],obj['z'])


def gap(p,rect):
    x,z = p
    l,b,r,t = rect
    return hypot(max(l-x,0,x-r),max(b-z,0,z-t))


class Floor(unittest.TestCase):
    def test_route_and_door_clearance(self):
        no_wall = h.hear('clear',h.SEAM,8)
        door = h.hear('open',h.SEAM,8)
        closed = h.hear('closed',h.SEAM,8)
        self.assertEqual([i['straight'] for i in (no_wall,door,closed)],[6,6,6])
        self.assertEqual(no_wall['distance'],6)
        self.assertTrue(no_wall['heard'])
        self.assertEqual(door['route'],((-3,0),(-3,1),(-3,2),(-2,2),(-1,2),(0,2),
                                        (1,2),(2,2),(3,2),(3,1),(3,0)))
        self.assertEqual(door['distance'],10)
        self.assertFalse(door['heard'])
        self.assertEqual(closed['route'],())
        self.assertIsNone(closed['distance'])
        self.assertFalse(closed['heard'])
        wall = h.geometry('open')['wall']
        self.assertAlmostEqual(min(gap(h.DOOR,w) for w in wall)-h.RADIUS,.18)
        self.assertEqual(h.geometry('open')['wall'],h.geometry('closed')['wall'])
        self.assertEqual(len(h.geometry('closed')['blocked']),9)

    def test_shortest_distance_matches_independent_portal_formula(self):
        # Crossing the barrier requires visiting (0,2), regardless of BFS tie breaks.
        for x in h.X:
            for z in h.Z:
                if x==0:
                    continue
                route = h.hear('open',(x,z),100)
                expected = abs(x+3)+abs(z) if x<0 else 3+2+x+abs(z-2)
                self.assertEqual(route['distance'],expected)
                self.assertTrue(all(dist(a,b)==1 for a,b in zip(route['route'],route['route'][1:])))
                self.assertEqual(h.DOOR in route['route'],x>0)
                self.assertEqual(h.hear('closed',(x,z),100)['heard'],x<0)

    def test_range_edges_and_unreachable(self):
        self.assertTrue(h.hear('open',h.SEAM,10)['heard'])
        self.assertFalse(h.hear('open',h.SEAM,10-1e-6)['heard'])
        self.assertFalse(h.hear('closed',h.SEAM,1e6)['heard'])
        self.assertTrue(h.hear('closed',h.GUARD,0)['heard'])
        self.assertEqual(h.hear('open',h.DOOR,5)['distance'],5)
        self.assertEqual(h.hear('open',h.GUARD,10,listener=h.SEAM)['distance'],10)

    def test_invalid_data(self):
        for point in ([0,1],[5,5],[False,2],[3.,0],[-6,0],[3],None):
            with self.assertRaises(ValueError):
                h.hear('open',point,10)
        for reach in (True,-1,float('nan'),float('inf'),'8'):
            with self.assertRaises(ValueError):
                h.hear('open',h.SEAM,reach)
        for t in (-1,True,1.25,None):
            with self.assertRaises(ValueError):
                h.frame('open-run',t)
        with self.assertRaises(ValueError):
            h.hear('closed',h.DOOR,10)
        with self.assertRaises(ValueError):
            h.frame('wrong',1)


class Clock(unittest.TestCase):
    def test_report_and_comparisons(self):
        report = h.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        trials = report['trials']
        self.assertEqual(len(trials),12)
        for layout,expected in (('clear',[False,True,True]),('open',[False,False,True]),
                                ('closed',[False,False,False])):
            take = [trials[layout+'-'+mode] for mode in ('quiet','walk','run')]
            self.assertEqual([r['heard'] for r in take],expected)
            self.assertEqual([r['range'] for r in take],[4,8,12])
            self.assertTrue(all(r['tick']==60 and r['source']==[3,0] for r in take))
            self.assertEqual(take[0]['route'],take[2]['route'])
        self.assertEqual(trials['open-run']['arrival'],597)
        self.assertEqual(trials['open-nut']['arrival'],432)
        self.assertEqual(trials['clear-walk']['arrival'],282)
        self.assertIsNone(trials['closed-run']['arrival'])

    def test_no_information_until_sound_then_one_pulse(self):
        with patch.object(h,'hear',side_effect=AssertionError):
            for case,t in (('open-nut',89),('open-run',59)):
                self.assertIsNone(h.frame(case,t)['lastEvent'])
        for case,row in h.report()['trials'].items():
            at = row['tick']
            pulses = []
            for t in range(row['last']+61):
                frame = h.frame(case,t)
                if frame['event'] is not None:
                    pulses.append(t)
                    self.assertEqual(frame['event']['source'],xz(frame['nut'] or frame['delivery']))
                self.assertEqual(frame['lastEvent'] is None,t<at)
                goal = tuple(row['source']) if row['heard'] and t>=at else None
                agent = frame['guard']
                self.assertEqual(agent['target'],goal)
                if goal is None:
                    self.assertEqual(agent['phase'],'idle')
                    self.assertEqual(xz(agent),h.GUARD)
                elif t < at+12:
                    self.assertEqual(agent['phase'],'react')
                else:
                    self.assertEqual(agent['phase']=='arrived',t>=row['arrival'])
            self.assertEqual(pulses,[at])

    def test_arrival_is_past_location(self):
        for tick,p in ((72,(-3,0)),(117,(-3,0)),(207,(-3,2)),(252,(-3,2)),
                       (357,(0,2)),(462,(3,2)),(507,(3,2)),(597,(3,0))):
            self.assertEqual(xz(h.frame('open-run',tick)['guard']),p)
        at = h.frame('open-run',597)
        self.assertEqual(xz(at['delivery']),(3,-3))
        self.assertEqual(at['guard']['travel'],10)
        self.assertEqual(dist(xz(at['delivery']),xz(at['guard'])),3)
        tossed = h.frame('open-nut',432)
        self.assertEqual(xz(tossed['guard']),(1,2))
        self.assertEqual(xz(tossed['delivery']),h.THROW)
        self.assertAlmostEqual(dist(xz(tossed['guard']),xz(tossed['nut'])),1)
        self.assertEqual(tossed['guard']['travel'],6)
        self.assertEqual(h.hear('open',h.THROW,8)['distance'],13)

    def test_cart_clearance_drive_and_wheel_travel(self):
        for case,row in h.report()['trials'].items():
            floor = h.geometry(h.CASES[case][0])
            blocks = floor['wall']+([floor['gate']] if floor['gate'] else [])
            previous = h.frame(case,0)
            for t in range(1,row['last']+2):
                now = h.frame(case,t)
                self.assertGreater(dist(xz(now['guard']),xz(now['delivery'])),2*h.RADIUS)
                for key,accel in (('guard',4),('delivery',3)):
                    a,b = previous[key],now[key]
                    for rect in blocks:
                        self.assertGreater(gap(xz(b),rect),h.RADIUS)
                    step = dist(xz(a),xz(b))
                    self.assertAlmostEqual(step,b['travel']-a['travel'])
                    self.assertAlmostEqual(step,(a['speed']+b['speed'])/(2*h.HZ))
                    self.assertLessEqual(abs(b['speed']-a['speed'])*h.HZ,accel+1e-8)
                    self.assertLessEqual(abs(b['yaw']-a['yaw'])*h.HZ,180)
                    if b['yaw']!=a['yaw']:
                        self.assertEqual(step,0.)
                    yaw = radians(b['yaw'])
                    self.assertAlmostEqual(b['x']-a['x'],step*sin(yaw))
                    self.assertAlmostEqual(b['z']-a['z'],step*cos(yaw))
                    self.assertAlmostEqual((b['leftRad']+b['rightRad'])*h.WHEEL/2,b['travel'])
                    self.assertAlmostEqual((b['leftRad']-a['leftRad']-b['rightRad']+a['rightRad'])
                                           *h.WHEEL/h.TRACK,radians(b['yaw']-a['yaw']))
                previous = now

    def test_throw_then_one_landing_and_a_finite_roll(self):
        self.assertAlmostEqual(hypot(*h.DIRECTION),1.)
        frames = [h.nut(t) for t in range(480)]
        self.assertEqual([t for t,s in enumerate(frames) if s['landedNow']],[90])
        self.assertEqual(xz(frames[30]),(4,-2))
        self.assertEqual(xz(frames[90]),(1,2))
        self.assertAlmostEqual(frames[150]['x'],.4)
        self.assertAlmostEqual(frames[150]['z'],2.8)
        self.assertEqual(frames[150],frames[-1])
        self.assertEqual(frames[29]['phase'],'held')
        self.assertEqual(frames[30]['phase'],'air')
        self.assertEqual(frames[90]['phase'],'rolling')
        self.assertEqual(frames[150]['phase'],'rest')
        self.assertEqual(max(range(len(frames)),key=lambda i:frames[i]['y']),57)
        for t,s in enumerate(frames):
            if 30<=t<90:
                self.assertGreater(s['y'],h.NUT_RADIUS)
                self.assertEqual((s['vx'],s['vz']),(-3,4))
                self.assertAlmostEqual(s['y']+s['vy']/60-9.8/7200,frames[t+1]['y'])
            if 90<=t<150:
                self.assertEqual(s['y'],h.NUT_RADIUS)
                self.assertAlmostEqual((frames[t+1]['angle']-s['angle'])*h.NUT_RADIUS,
                                       dist(xz(s),xz(frames[t+1])))
            for rect in h.geometry('open')['wall']:
                self.assertGreater(gap(xz(s),rect),h.NUT_RADIUS)


if __name__=='__main__':
    unittest.main()
