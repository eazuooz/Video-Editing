"""Finite repair scripts. Every outcome is in the bench, not a player sample."""
from itertools import product
import json
import math
import unittest

import pulse189 as m


class Pulse(unittest.TestCase):
    def test_geometry_speed_and_exposure(self):
        for route in m.ROUTES:
            last=0.
            exposed=0
            for t in range(121):
                f=m.frame(route,'none',t)
                self.assertAlmostEqual(f['x']-last,.05 if f['moving'] else 0.)
                self.assertAlmostEqual(math.dist(f['source'],f['switch']),f['distance'])
                self.assertAlmostEqual(f['distance']-sum(m.RADII),f['gap'])
                self.assertGreaterEqual(f['gap'],0.)
                exposed+=not f['covered']
                self.assertEqual(f['exposedTicks'],exposed)
                last=f['x']
        self.assertTrue(m.path('advance',10)['covered'])
        self.assertFalse(m.path('advance',11)['covered'])
        self.assertEqual(m.path('advance',120)['exposedTicks'],110)

    def test_shelter_and_remote(self):
        for t in range(121):
            a=m.frame('hide','shelter',t)
            b=m.frame('hide','trigger',t)
            c=m.frame('remote','trigger',t)
            self.assertEqual((a['x'],b['x'],c['x']),(0,0,0))
            self.assertEqual(a['hp'],5 if t>=60 else 3)
            self.assertEqual(b['hp'],3)
            self.assertEqual(c['hp'],a['hp'])
            self.assertEqual(c['off'],t>=60)
        self.assertEqual(m.frame('remote','trigger',60)['events'],['disable','recover'])
        self.assertEqual(m.frame('remote','touch',60)['events'],['disable'])
        self.assertEqual(m.frame('advance','shelter',120)['hp'],3)

    def test_close_command_is_not_just_proximity(self):
        a=m.frame('advance','touch',60)
        b=m.frame('short','touch',60)
        c=m.frame('walk','touch',60)
        self.assertEqual((a['gap'],b['gap'],c['gap']),(0.,.05,0.))
        self.assertEqual((a['off'],b['off'],c['off']),(True,True,False))
        self.assertEqual([r['hp'] for r in (a,b,c)],[5,3,3])
        for t in range(121):
            self.assertEqual(m.path('advance',t)['x'],m.path('walk',t)['x'])
            f=m.frame('short','trigger',t)
            g=m.frame('short','touch',t)
            for key in ('x','covered','off','command','beam','field'):
                self.assertEqual(f[key],g[key])
        self.assertEqual(m.frame('short','trigger',60)['hp'],5)

    def test_exact_timing_and_matched_path(self):
        for t in range(121):
            early=m.frame('advance','counter',t)
            late=m.frame('late','counter',t)
            for key in ('x','source','covered','field','exposedTicks'):
                self.assertEqual(early[key],late[key])
            self.assertEqual(early['windowOpen'],0<t<=60)
            self.assertEqual(early['hp'],5 if t>=60 else 3)
            self.assertEqual(late['hp'],3)
        self.assertTrue(m.frame('late','counter',61)['off'])
        self.assertEqual(m.frame('late','touch',61)['hp'],5)
        self.assertEqual(m.frame('remote','counter',60)['hp'],5)

    def test_waiting_can_help_when_a_spark_is_due(self):
        for route in ('advance','delay'):
            self.assertEqual(m.frame(route,'touch',44,'spark')['hp'],3)
            self.assertEqual(m.frame(route,'touch',120)['hp'],5)
        self.assertEqual(m.frame('advance','touch',45,'spark')['hp'],2)
        self.assertEqual(m.frame('delay','touch',45,'spark')['hp'],3)
        self.assertEqual(m.frame('advance','touch',60,'spark')['hp'],4)
        self.assertEqual(m.frame('delay','touch',104,'spark')['hp'],3)
        self.assertEqual(m.frame('delay','touch',105,'spark')['hp'],5)
        self.assertEqual(m.shortest('touch','spark'),dict(metres=3.,routes=['delay']))

    def test_boundary_crossing_is_separate_from_area_penalty(self):
        for t in range(121):
            hide=m.frame('hide','none',t,'shrink')
            walk=m.frame('walk','none',t,'shrink')
            self.assertTrue(hide['covered'])
            self.assertEqual(hide['field']['inside'],t<=80)
            self.assertTrue(walk['field']['inside'])
            self.assertEqual(hide['hp'],3 if t<120 else 2)
            self.assertEqual(walk['hp'],3)
            self.assertFalse(walk['off'])
        self.assertEqual(m.field('hide',80,'shrink')['radius'],3.)
        self.assertEqual(m.frame('hide','none',120,'shrink')['events'],['pulse','damage'])

    def test_count_once_and_no_overheal(self):
        for route,rule,pressure in product(m.ROUTES,m.RULES,m.FIELDS):
            hp=5
            events=[]
            for t in range(121):
                f=m.frame(route,rule,t,pressure)
                hp+=sum({'impact':-2,'damage':-1,'recover':2}.get(k,0) for k in f['events'])
                self.assertEqual(hp,f['hp'])
                self.assertTrue(0<=hp<=m.CAP)
                events.extend(f['events'])
            for k in ('impact','disable','damage','recover','pulse'):
                self.assertLessEqual(events.count(k),1)

    def test_objective_reports_ties_and_none(self):
        self.assertEqual(m.shortest('none'),dict(metres=None,routes=[]))
        self.assertEqual(m.shortest('shelter'),dict(metres=0.,routes=['hide','remote']))
        self.assertEqual(m.shortest('trigger'),dict(metres=0.,routes=['remote']))
        self.assertEqual(m.shortest('touch'),dict(metres=3.,routes=['advance','late','delay']))
        r=m.report()
        self.assertFalse(r['humanChoiceMeasured'])
        self.assertEqual(r['finalHp']['touch'],[3,3,3,5,5,5,3])
        for value in (r,m.frame('advance','touch',61),m.frame('hide','none',119,'shrink')):
            self.assertEqual(value,json.loads(json.dumps(value,allow_nan=False)))

    def test_invalid_inputs(self):
        for args in (('hide','none',-1),('hide','none',121),('walk','touch',True),
                     ('hide','shelter',1.5),('other','touch',0),('hide','other',0),
                     ('advance','touch',0,'other')):
            with self.assertRaises(ValueError):
                m.frame(*args)


if __name__=='__main__':
    unittest.main()
