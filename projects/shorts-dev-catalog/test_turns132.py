"""Deterministic permit, point and contact checks on every 60 Hz sample."""
from math import dist, hypot
import json
import unittest

import turns132 as m


class Drill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = m.report()
        cls.cases = cls.report['cases']

    def test_one_in_eight(self):
        free = m.trajectory('free')
        self.assertEqual((free[30]['hits'],free[30]['points']),(list(range(8)),125))
        one = m.trajectory('one')
        self.assertEqual(one[0]['holders'],[0])
        self.assertEqual(one[0]['queue'],list(range(1,8)))
        self.assertEqual(one[59]['holders'],[0])
        self.assertEqual((one[60]['releases'],one[60]['grants'],one[60]['holders']),([0],[1],[1]))
        self.assertEqual(one[480]['holders'],[])
        self.assertEqual([t for t,r in enumerate(one) if r['hits']],list(range(30,480,60)))
        self.assertEqual((self.cases['one']['longestWait'],self.cases['one']['lastHit']),(420,450))

    def test_three_permits_change_first_wave(self):
        light,heavy = [m.frame(m.trial(k),30) for k in ('light3','heavy3')]
        self.assertEqual([r['id'] for r in light['robots']],[r['id'] for r in heavy['robots']])
        self.assertEqual(light['hits'],[1,2,4])
        self.assertEqual(heavy['hits'],[0,3,6])
        self.assertEqual((light['spent'],heavy['spent']),(6,15))
        self.assertEqual((light['points'],heavy['points']),(30,75))

    def test_scores_capacity_and_timing(self):
        for cap,expect in [(5,(3,45,360)),(7,(4,70,240)),(9,(6,90,180))]:
            data = self.cases[f'limit{cap}']
            self.assertEqual(data['order'],list(m.ORDER))
            self.assertEqual((data['hitsBefore2s'],data['pointsBefore2s'],data['endTick']),expect)
            self.assertEqual((data['totalHits'],data['totalPoints']),(8,125))
            for r in data['turns']:
                self.assertEqual((r['end']-r['start'],r['hit']-r['start']),(60,30))
        first = m.frame(m.trial('limit7'),30)
        self.assertEqual((first['holders'],first['spent'],first['points']),([0,1],7,35))

    def test_no_bypass_or_overbooking(self):
        turns = m.schedule((0,3,1,2),budget=7)
        # Robot 1 could fit with 0, but 3 is first in line.
        self.assertEqual([r['start'] for r in turns],[0,60,60,120])
        for slots in range(1,9):
            for budget in range(5,16):
                turns = m.schedule(slots=slots,budget=budget)
                for r in turns:
                    state = m.frame(turns,r['start'])
                    self.assertLessEqual(len(state['holders']),slots)
                    self.assertLessEqual(state['spent'],budget)
        self.assertEqual([r['start'] for r in m.schedule(m.LIGHT,budget=4)],[0,0,60,60,120])

    def test_interruptions_release_once(self):
        path = m.trajectory('interrupted')
        self.assertEqual((path[24]['releases'],path[24]['grants']),([0],[1]))
        self.assertEqual(path[24]['robots'][0]['phase'],'withdraw')
        self.assertFalse(path[30]['hits'])
        self.assertEqual(path[54]['hits'],[1])
        self.assertEqual(path[-1]['total'],100)
        for stop,points in ((1,10),(29,10),(30,10),(31,35),(59,35)):
            turns = m.schedule((0,1),slots=1,cancel={0:stop})
            self.assertEqual(turns[1]['start'],stop)
            self.assertEqual(m.frame(turns,m.duration(turns))['total'],points)
        # Independent interruptions matter when two attacks hold capacity.
        turns = m.schedule((0,1,3,2),budget=7,cancel={0:12,1:26})
        self.assertEqual([r['start'] for r in turns],[0,0,12,26])

    def test_contact_shape_and_single_hit(self):
        for case,data in self.cases.items():
            rows = m.trajectory(case)
            self.assertEqual(len(rows),data['endTick']+1)
            total = 0
            for tick,s in enumerate(rows):
                self.assertEqual(s['tick'],tick)
                if data['budget']:
                    self.assertLessEqual(s['spent'],data['budget'])
                if data['slots']:
                    self.assertLessEqual(len(s['holders']),data['slots'])
                self.assertFalse(set(s['queue'])&set(s['holders']))
                self.assertTrue(set(s['hits'])<=set(s['holders']))
                for p in s['robots']:
                    self.assertEqual(p['holds'],p['id'] in s['holders'])
                    self.assertEqual(p['hitNow'],p['id'] in s['hits'])
                    self.assertAlmostEqual(hypot(p['dx'],p['dz']),1.)
                    tip = hypot(p['tipX'],p['tipZ'])
                    self.assertGreaterEqual(tip,m.PAD-1e-10)
                    self.assertEqual(abs(tip-m.PAD)<1e-10,p['phase']=='strike')
                    if p['hitNow']:
                        self.assertAlmostEqual(tip,m.PAD)
                    self.assertAlmostEqual(dist((p['x'],p['z']),(p['tipX'],p['tipZ'])),p['extension'])
                total += s['points']
                self.assertEqual(s['total'],total)
            self.assertEqual(total,data['totalPoints'])
            self.assertEqual(sum(r['points'] for r in rows[:120]),data['pointsBefore2s'])
            self.assertEqual(max(len(r['hits']) for r in rows),data['peakHits'])
            self.assertEqual(max(r['points'] for r in rows),data['peakPoints'])
            self.assertEqual(sum(len(r['releases']) for r in rows),8)
            self.assertEqual(rows[-1]['holders'],[])
            self.assertTrue(all(p['phase']=='done' for p in rows[-1]['robots']))

    def test_replay_and_json(self):
        self.assertEqual(self.report,json.loads(json.dumps(self.report,allow_nan=False)))
        self.assertEqual(self.report,m.report())
        self.assertFalse(self.report['measuredTime'] or self.report['gameInternals'])
        first = m.trial('limit7')
        first[0]['cost'] = 55
        self.assertEqual(m.trial('limit7')[0]['cost'],5)

    def test_input_validation(self):
        for kwargs in (dict(slots=0),dict(slots=True),dict(budget=4),dict(budget=5.5),
                       dict(order=[]),dict(order=(2,2)),dict(order=(-1,)),
                       dict(cancel={0:0}),dict(cancel={0:60}),dict(cancel={9:7})):
            with self.assertRaises(ValueError):
                m.schedule(**kwargs)
        for tick in (-1,61,True):
            with self.assertRaises(ValueError):
                m.frame(m.trial('free'),tick)
        with self.assertRaises(ValueError):
            m.trial('missing')


if __name__=='__main__':
    unittest.main()
