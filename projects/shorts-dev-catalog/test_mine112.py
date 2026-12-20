"""Read-only checks of 112-pilot dialogue plus isolated CPU mine fixtures."""
import json
from itertools import combinations, product
from math import ceil, sqrt
from pathlib import Path
import unittest

import mine112 as m


class MineScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = m.model()

    def test_all_dialogue_cues(self):
        draft = json.loads(Path(__file__).with_name('drafts').joinpath('112-pilot.json').read_bytes())
        self.assertEqual(list(self.rows), [d['shot'] for d in draft['experiments']])
        for d in draft['experiments']:
            cues = [line['id'] for line in draft['lines'] if line['shot'] == d['shot']]
            self.assertEqual(self.rows[d['shot']]['cues'], cues)
            self.assertEqual(cues, d['cues'])

    def test_initial_scope_and_aim(self):
        full, local = self.rows['D1'], self.rows['D2']
        self.assertEqual(full['sizes'], [12, 8, 8])
        self.assertEqual((full['reads'], full['loaded']), (5, 'ABCDE'))
        self.assertEqual((local['reads'], local['loaded']), (3, 'ABC'))
        self.assertEqual(full['aim'], (m.VEIN, m.ORE))
        for key in ('start', 'aim', 'surface'):
            self.assertEqual(full[key], local[key])

    def test_palette_and_single_edit(self):
        self.assertEqual(self.rows['D3']['cells'], [1, 1, 1])
        self.assertEqual(self.rows['D4']['cells'], [1, 0, 1])
        self.assertEqual(self.rows['D4']['changes'], 1)
        self.assertEqual(len(set(m.index(p) for p in product(range(12), range(8), range(8)))), 768)
        for p in [(-1, 2, 3), (12, 0, 0), (0, 8, 0), (0, 0, 8), (False, 1, 1), (2, 1.1, 3)]:
            with self.assertRaises(ValueError):
                m.index(p)

    def test_ballistic_fall_and_collector(self):
        a, b = self.rows['D5'], self.rows['D6']
        for key in ('before', 'release', 'heights', 'contactTick'):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a['before']['source'], 3)
        self.assertEqual(a['release'], dict(source=0, target=0, moving=1, centerY=5.5, pickups=0))
        self.assertEqual(a['contactTick'], ceil(sqrt(2*4/9.81)*60))
        self.assertTrue(all(h > 1.5 for h in a['heights']))
        self.assertTrue(all(p > q for p, q in zip(a['heights'], a['heights'][1:])))
        self.assertAlmostEqual(a['heights'][30], 5.5 - 9.81/8)
        self.assertEqual(a['after'], dict(source=0, target=3, moving=0, centerY=None, pickups=0))
        self.assertEqual(b['after'], dict(source=0, target=0, moving=0, centerY=None, pickups=1))

    def test_one_face_removed_five_revealed(self):
        pair, cut = self.rows['D7'], self.rows['D8']
        self.assertEqual((pair['apart'], pair['together']), (12, 10))
        self.assertEqual(cut['lost'], [((20, 3, 5), (0, 0, -1))])
        self.assertEqual(len(cut['revealed']), 5)
        self.assertEqual({tuple(a+b for a,b in zip(p,d)) for p,d in cut['revealed']}, {(20, 3, 5)})
        self.assertEqual(cut['delta'], 4)
        self.assertEqual(self.rows['D9']['counts']['B'], cut['before']+4)
        self.assertEqual(cut['aim'], ((8, 3, 6), m.STONE))

    def test_save_release_and_return(self):
        out, log, back = [self.rows['D'+str(i)] for i in (10, 11, 12)]
        self.assertEqual(out['loaded'], ['ABC', 'BCD', 'CDE'])
        self.assertTrue(out['released'])
        self.assertEqual(log['events'], [('read', 'D', 'ABCD'), ('release', 'A', 'BCD'),
                                         ('read', 'E', 'BCDE'), ('save', 'B', 'BCDE'),
                                         ('release', 'B', 'CDE')])
        self.assertEqual(len(log['edits']), 5)
        self.assertIn([*m.VEIN, m.AIR], log['edits'])
        self.assertEqual(back['loaded'], ['CDE', 'BCD', 'ABC'])
        self.assertEqual(back['events'][:2], [('read', 'B', 'BCDE'), ('restore', 'B', 'BCDE')])
        self.assertEqual((back['original'], back['restored']), (2, 0))
        self.assertEqual(back['aim'], self.rows['D8']['aim'])
        self.assertEqual(back['surface'], self.rows['D9']['surface'])


class MineEdgeCases(unittest.TestCase):
    def test_fresh_load_never_reads_distant_files(self):
        with m.fixture() as root:
            # A broken distant file must only matter when entering its neighbourhood.
            (root/'E.bin').write_bytes(b'')
            mine = m.Mine(root)
            self.assertEqual(mine.move('C'), 'BCD')
            with self.assertRaises(ValueError):
                mine.move('D')
            self.assertEqual((mine.position, mine.loaded), ('C', 'BCD'))
            with self.assertRaises(ValueError):
                m.Mine(root, all_five=True)

    def test_every_2x2x2_subset_by_shared_pairs(self):
        domain = list(product(range(2), repeat=3))
        for mask in range(256):
            cells = {p for i, p in enumerate(domain) if mask & (1 << i)}
            pairs = sum(sum(abs(x-y) for x,y in zip(a,b)) == 1 for a,b in combinations(cells, 2))
            self.assertEqual(len(m.faces(cells)), 6*len(cells) - 2*pairs)

    def test_both_chunk_seams_follow_loaded_neighbors(self):
        with m.fixture() as root:
            mine = m.Mine(root)
            left = ((12, 0, 1), (-1, 0, 0))
            right = ((35, 0, 1), (1, 0, 0))
            self.assertNotIn(left, mine.mesh['B'])
            self.assertIn(right, mine.mesh['C'])
            mine.move('C')
            self.assertIn(left, mine.mesh['B'])
            self.assertNotIn(right, mine.mesh['C'])
            self.assertNotIn(((36, 0, 1), (-1, 0, 0)), mine.mesh['D'])
            mine.move('B')
            mine.dig('A', (11, 0, 1))
            self.assertIn(left, mine.mesh['B'])
            self.assertIn(right, mine.mesh['C'])

    def test_one_body_and_single_pickup(self):
        with m.fixture() as root:
            mine = m.Mine(root, collector=True)
            mine.dig('B', m.SUPPORT)
            mine.move('C')
            with self.assertRaises(ValueError):
                mine.move('D')
            while mine.active is not None:
                state = mine.tick()
                self.assertEqual(sum(value == m.GRAVEL for value in mine.data['B'])
                                 + state['moving'] + state['pickups'], 1)
            with self.assertRaises(ValueError):
                mine.move('D')
            self.assertEqual(mine.take_pickup(), m.GRAVEL)
            with self.assertRaises(ValueError):
                mine.take_pickup()
            self.assertEqual(mine.move('D'), 'CDE')

    def test_invalid_drop_keeps_support_and_origin(self):
        with m.fixture() as root:
            mine = m.Mine(root)
            mine.dig('B', (5,0,2))
            with self.assertRaises(ValueError):
                mine.dig('B', m.SUPPORT)
            self.assertEqual((mine.cell('B', m.SUPPORT), mine.cell('B', m.TOP)), (1, 3))
            self.assertIsNone(mine.active)

    def test_persistent_edits_survive_second_trip_without_touching_base(self):
        with m.fixture() as root:
            base = (root/'B.bin').read_bytes()
            mine = m.Mine(root)
            mine.dig('B', m.VEIN)
            with self.assertRaises(ValueError):
                mine.dig('B', m.VEIN)
            for name in 'CDCB':
                mine.move(name)
            mine.dig('B', m.ROW[1])
            mine.move('C')
            mine.move('D')
            other = m.Mine(root)
            self.assertEqual(other.edits['B'], {m.VEIN: 0, m.ROW[1]: 0})
            self.assertEqual((root/'B.bin').read_bytes(), base)
        self.assertFalse(root.exists())

    def test_reject_bad_delta_and_non_adjacent_move(self):
        with m.fixture() as root:
            mine = m.Mine(root)
            for name in ('B', 'D', 'X', 'AB', ''):
                with self.assertRaises(ValueError):
                    mine.move(name)
            self.assertEqual(mine.move('A'), 'AB')
            for bad in ([[1,2,3,4]], [[-1,2,3,0]], [[1,2,3,0]]*2):
                (root/'B.edits.json').write_text(json.dumps(bad), encoding='ascii')
                with self.assertRaises(ValueError):
                    m.Mine(root)


if __name__ == '__main__':
    unittest.main()
