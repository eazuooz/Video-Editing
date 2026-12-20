"""Independent checks for the local edge rules and the visible examples."""
import json
import random
import unittest
from itertools import product

import mosaic131 as m


class Greenhouse(unittest.TestCase):
    def test_edge_table(self):
        self.assertEqual(m.TILES, (0,3,5,6,7,9,10,11,12,13,14,15))
        for side,opposite in ((1,4),(2,8),(4,1),(8,2)):
            for a,b in product(m.TILES, repeat=2):
                expected = bool(a & side) == bool(b & opposite)
                self.assertEqual(m.matches(a,side,b), expected)
                self.assertEqual(m.matches(b,opposite,a), expected)
        self.assertEqual(list(m.neighbours(3,2,2)), [(4,5),(8,1)])
        self.assertEqual(list(m.neighbours(1,1,0)), [])

    def test_visible_elimination(self):
        q = m.focus()
        self.assertEqual(q['counts'], [12,7,3,1])
        self.assertEqual(q['choices'][1:], [[9,10,11,12,13,14,15],[10,12,14],[10]])
        changes = [e for e in q['events'] if e['cell']==4]
        self.assertEqual([e['source'] for e in changes], [3,1,7])
        self.assertEqual([e['side'] for e in changes], [8,1,4])
        for e in changes:
            self.assertLess(set(e['after']),set(e['before']))

    def test_front_and_two_halves(self):
        s = m.halves()
        self.assertEqual(s['initial'][8:16], [[0,10]]*8)
        self.assertEqual([(e['source'],e['cell']) for e in s['propagation']],
                         [(i,i+1) for i in range(8,15)])
        self.assertTrue(all(e['after']==[10] for e in s['propagation']))
        self.assertEqual(s['independent']['seams'], 37)
        self.assertEqual(s['independent']['mismatches'], [[11,12]])
        self.assertEqual(s['independent']['reachable'], [8,9,10,11])
        self.assertEqual(s['independent']['route'], [])
        self.assertEqual(s['border'], [False,True,False])
        self.assertEqual(s['changed'], [12,13,14,15])
        self.assertEqual(s['whole'],s['repaired'])
        self.assertEqual(s['whole']['route'], list(range(8,16)))
        self.assertEqual(s['conflict']['before'], [0])
        self.assertEqual(s['conflict']['after'], [])
        self.assertEqual([e['cell'] for e in s['redoEvents']], [4,5,6,7])

    def test_fixed_bed_can_force_contradiction_at_distance(self):
        b = m.strip(4)
        b.boundary(4, m.W, True)
        b.pin(7, m.BED)
        b.propagate()
        self.assertIsNotNone(b.failure)
        self.assertEqual(b.options[b.failure], ())
        self.assertEqual(b.events[-1]['after'], [])
        with self.assertRaises(ValueError):
            b.tiles()
        with self.assertRaises(ValueError):
            b.pin(4,m.ROW)

    def test_small_cases_against_exhaustive_enumeration(self):
        # No hidden corner or diagonal rule. All solutions of a 2x2 with
        # closed exterior and west/east gates on the top row are retained.
        solutions = []
        for a,b,c,d in product(m.TILES, repeat=4):
            if a&1 or b&1 or c&(4|8) or d&(2|4) or not a&8 or not b&2:
                continue
            if (bool(a&2)==bool(b&8) and bool(a&4)==bool(c&1)
                    and bool(b&4)==bool(d&1) and bool(c&2)==bool(d&8)):
                solutions.append([a,b,c,d])
        self.assertGreater(len(solutions),1)
        for seed in range(12):
            b = m.Board(2,2)
            for cell,side,opened in ((0,1,False),(0,8,True),(1,1,False),(1,2,True),
                                     (2,4,False),(2,8,False),(3,4,False),(3,2,False)):
                b.boundary(cell,side,opened)
            b.propagate()
            for sol in solutions:
                for tile,domain in zip(sol,b.options):
                    self.assertIn(tile,domain)
            b.collapse(seed)
            self.assertIn(b.tiles(),solutions)

    def test_generation_replays_with_no_hidden_assignments(self):
        q = m.garden()
        domains = [list(m.TILES) for _ in range(24)]
        for e in q['events']:
            i = e['cell']
            self.assertEqual(e['before'],domains[i])
            self.assertLess(set(e['after']),set(domains[i]))
            if e['cause']=='choose':
                expected = min((len(d),j) for j,d in enumerate(domains) if len(d)>1)
                self.assertEqual((len(domains[i]),i),expected)
                self.assertEqual(len(e['after']),1)
            elif e['cause']=='propagate':
                j = e['source']
                self.assertIn((e['side'],j),m.neighbours(6,4,i))
                supported = [t for t in domains[i] if any(
                    m.matches(t,e['side'],u) for u in domains[j])]
                self.assertEqual(e['after'],supported)
            else:
                self.assertEqual(e['cause'],'boundary')
            domains[i] = e['after']
        self.assertEqual([[t] for t in q['tiles']],domains)
        self.assertEqual(q['seams'],38)
        self.assertEqual(q['mismatches'],[])
        self.assertEqual(q['route'],[6,0,1,2,3,4,5,11])
        self.assertEqual(q['walkable'],20)
        self.assertEqual(len(q['reachable']),16)
        self.assertNotEqual(m.garden(12)['tiles'],q['tiles'])

    def test_matching_is_not_a_route_check(self):
        example = m.gate_pair()
        a,b = example['split'],example['joined']
        for trial in (a,b):
            self.assertEqual(trial['mismatches'],[])
            self.assertEqual(trial['seams'],38)
            self.assertEqual(trial['walkable'],12)
            self.assertTrue(trial['tiles'][6]&8 and trial['tiles'][11]&2)
        self.assertFalse(a['route'])
        self.assertEqual(len(a['reachable']),6)
        self.assertEqual(len(b['reachable']),12)
        self.assertEqual(b['route'],[6,7,8,9,10,11])
        self.assertEqual([x^y for x,y in zip(a['tiles'],b['tiles'])],[0]*8+[2,8]+[0]*14)

    def test_coordinate_control_is_independent_of_chunk_order(self):
        for seed in range(10):
            for k in range(9):
                right = m.samples(k,8,seed)
                self.assertEqual(m.samples(0,k,seed)+right,m.samples(0,8,seed))
        result = m.coordinate_control()
        self.assertTrue(result['same'])
        self.assertEqual(result['mismatches'], [[13,14]])

    def test_report_is_local_repeatable_and_json_safe(self):
        before = random.getstate()
        report = json.loads(json.dumps(m.report(),allow_nan=False))
        self.assertEqual(report,m.report())
        self.assertEqual(before,random.getstate())
        self.assertFalse(report['gameInternals'] or report['measuredTime'])

    def test_invalid_inputs_and_degenerate_grid(self):
        b = m.Board(1,1)
        with self.assertRaises(ValueError):
            b.tiles()
        for side in m.SIDES:
            b.boundary(0,side,False)
        b.propagate()
        self.assertEqual(b.tiles(),[0])
        self.assertEqual(m.inspect(1,1,[0],0,0)['route'],[])
        for call in (lambda:m.Board(0,1),lambda:m.Board(1,True),
                     lambda:b.pin(-1,0),lambda:b.pin(0,1),lambda:b.pin(0,False),
                     lambda:m.Board(2,1).boundary(0,m.E,True),
                     lambda:b.boundary(0,m.W,1),lambda:b.collapse(1.5),
                     lambda:m.inspect(1,1,[],0,0),lambda:m.samples(4,2)):
            with self.assertRaises(ValueError):
                call()


if __name__ == '__main__':
    unittest.main()
