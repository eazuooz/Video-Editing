"""Lightweight CPU checks of the 115 draft and hourglass, with no media or engine."""
import json
import unittest

import hourglass115 as h


def position(row):
    (uid, kind, pos), = row['after']['particles']
    return pos


class DraftCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {k: v['passes'] for k, v in h.model().items()}

    def test_115_draft_and_study_binding(self):
        report = h.summary()
        self.assertTrue(report['cpuOnly'])
        self.assertEqual(list(report['shots']), [f'D{i}' for i in range(1, 12)])
        self.assertEqual([i for s in report['shots'].values() for i in s['cues']],
                         [i for i in range(3, 42) if i not in (22, 23)])
        json.dumps(h.model(), allow_nan=False)

    def test_d1_hook_repeated_in_d8(self):
        suspended = self.rows['D1']['suspended']
        self.assertEqual(suspended, self.rows['D8']['first'])
        self.assertTrue(suspended['after']['gateOpen'])
        self.assertEqual(position(suspended), (4, 4))
        self.assertEqual(suspended['checked'], 0)

    def test_d2_d3_single_cell_comparisons(self):
        expected = [('D2', 'straight', (4, 5)), ('D2', 'diagonal', (5, 5)),
                    ('D3', 'sand', (4, 4)), ('D3', 'water', (3, 4))]
        for shot, case, dest in expected:
            row = self.rows[shot][case]
            self.assertEqual(row['order'], [(4, 4)])
            self.assertEqual(row['before']['particles'],
                             [(1, 'water' if case == 'water' else 'sand', (4, 4))])
            self.assertEqual(position(row), dest)
            self.assertEqual(row['before']['sideGap'], case == 'diagonal')
            self.assertEqual(row['after']['gateOpen'], case == 'straight')

    def test_d4_d5_d6_same_start_different_order_and_stamp(self):
        down, up, marked = (self.rows[shot][name] for shot, name in
                            [('D4', 'down'), ('D5', 'up'), ('D6', 'marked')])
        for row in (down, up, marked):
            self.assertEqual(row['before'], down['before'])
            self.assertEqual(set(row['order']), h.BOARD)
            self.assertEqual(row['checked'], 99)
        self.assertEqual(down['order'], [(x, y) for y in range(11) for x in range(9)])
        self.assertEqual(up['order'], [(x, y) for y in range(10, -1, -1) for x in range(9)])
        self.assertEqual(marked['order'], down['order'])
        self.assertEqual(down['moves'], [(1, (4, y), (4, y+1)) for y in range(4, 9)])
        # It is inspected once more at rest against the floor.
        self.assertEqual(len(down['processed']), 6)
        self.assertEqual([position(r) for r in (down, up, marked)], [(4, 9), (4, 5), (4, 5)])
        self.assertEqual(up['skipped'], [])
        self.assertEqual(marked['skipped'], [(1, (4, 5))])
        self.assertEqual(marked['moves'], up['moves'])
        later = self.rows['D6']['later']
        self.assertEqual(later['turn'], marked['turn']+1)
        self.assertEqual(later['moves'], [(1, (4, 5), (4, 6))])

    def test_d7_d8_d9_no_push_or_gate_reset(self):
        closed = self.rows['D7']['closed']
        self.assertEqual((closed['checked'], closed['following']), (99, []))
        self.assertFalse(closed['after']['gateOpen'])
        idle = self.rows['D8']
        for row in idle.values():
            self.assertEqual(row['after'], dict(closed['after'], gateOpen=True))
            self.assertEqual((row['order'], row['moves'], row['following']), ([], [], []))
        wake = self.rows['D9']['manual']
        self.assertEqual(wake['turn'], closed['turn']+3)
        self.assertEqual(wake['before'], idle['second']['after'])
        self.assertEqual(wake['order'], [(4, 4)])
        self.assertEqual(wake['moves'], [(1, (4, 4), (4, 5))])
        self.assertTrue(wake['after']['gateOpen'])

    def test_d10_identical_one_grain_result(self):
        full, near = self.rows['D10']['full'], self.rows['D10']['near']
        self.assertEqual((full['checked'], near['checked']), (99, 9))
        self.assertEqual(near['order'], [(x, y) for y in (6, 5, 4) for x in (3, 4, 5)])
        for key in ['turn', 'before', 'after', 'moves', 'following']:
            self.assertEqual(full[key], near[key])
        self.assertEqual(near['moves'], [(1, (4, 4), (4, 5))])
        self.assertEqual(set(near['following']), {(x, y) for x in (3, 4, 5) for y in range(3, 7)})

    def test_d11_five_moves_one_confirmation_then_empty(self):
        path = [self.rows['D10']['near'], *self.rows['D11'].values()]
        self.assertEqual([r['checked'] for r in path], [9, 12, 12, 12, 12, 12, 0])
        self.assertEqual([position(r)[1] for r in path], [5, 6, 7, 8, 9, 9, 9])
        self.assertEqual([len(r['moves']) for r in path], [1, 1, 1, 1, 1, 0, 0])
        for prev, cur in zip(path, path[1:]):
            self.assertEqual(prev['after'], cur['before'])
            self.assertEqual(prev['following'], sorted(cur['order']))
            self.assertEqual(prev['turn']+1, cur['turn'])
        self.assertEqual(path[5]['processed'], [(1, (4, 9))])
        self.assertEqual(path[5]['following'], [])

    def test_all_visits_unique_particles_conserved(self):
        for group in self.rows.values():
            for row in group.values():
                self.assertEqual(len(set(row['order'])), row['checked'])
                self.assertEqual(len(row['order']), row['checked'])
                self.assertEqual([p[:2] for p in row['before']['particles']],
                                 [p[:2] for p in row['after']['particles']])
                self.assertEqual(len(row['following']), len(set(row['following'])))


class HourglassLimits(unittest.TestCase):
    def test_stack_changes_the_first_pass(self):
        compare = h.stack_limit()
        full, near = compare['full'], compare['near']
        self.assertEqual(full[0]['before'], near[0]['before'])
        self.assertEqual(full[0]['moves'], [(1, (4, 4), (4, 5)), (2, (4, 3), (4, 4))])
        self.assertEqual(near[0]['moves'], [(1, (4, 4), (4, 5))])
        self.assertIn((4, 3), near[0]['following'])
        self.assertIn((2, (4, 3), (4, 4)), near[1]['moves'])

    def test_closed_gate_prepass_would_spoil_the_stack(self):
        board = h.Hourglass(((h.SAND, (4, 4)), (h.SAND, (4, 3))))
        row = board.step(full=True)
        self.assertEqual(row['moves'], [(2, (4, 3), (3, 4))])

    def test_bottom_up_alone_does_not_protect_water(self):
        # From x=1 the left wall forces water to the right. The scan next visits x=2.
        def run(mark):
            return h.Hourglass(((h.WATER, (1, 4)),)).step(full=True, stamp=mark)
        self.assertEqual(run(False)['moves'], [(1, (1, 4), (2, 4)), (1, (2, 4), (1, 4))])
        self.assertEqual(run(True)['moves'], [(1, (1, 4), (2, 4))])
        self.assertEqual(run(True)['skipped'], [(1, (2, 4))])

    def test_clipped_neighbours_and_deduplication(self):
        for x in range(9):
            for y in range(11):
                expected = {(a, b) for a in range(9) for b in range(11)
                            if max(abs(a-x), abs(b-y)) <= 1}
                self.assertEqual(h.region((x, y)), expected)
        board = h.settled()
        board.schedule((0, 0))
        board.schedule(h.START)
        board.open_gate()
        board.open_gate()
        row = board.step()
        self.assertEqual(set(row['order']), h.region(h.GATE) | {(0, 0)})
        self.assertEqual(row['checked'], 10)

    def test_only_registering_gate_cannot_awaken_sand(self):
        board = h.settled()
        board.open_gate(notify=False)
        board.schedule(h.GATE)
        self.assertTrue(board.empty(h.GATE))
        self.assertEqual(position(board.step()), h.START)
        self.assertEqual(board.step()['checked'], 0)

    def test_wall_floor_and_invalid_input(self):
        board = h.Hourglass()
        for pos in ((0, 4), (8, 8), (4, 10), h.GATE, h.START):
            self.assertFalse(board.empty(pos))
        for bad in ((-1, 5), (9, 2), (2, 11), (True, 3), (1.0, 2), (0,), None):
            self.assertFalse(board.empty(bad))
            with self.assertRaises(ValueError):
                board.schedule(bad)
            with self.assertRaises(ValueError):
                h.region(bad)
        for particles in (((h.SAND, (4, 10)),), (('lava', h.START),),
                          ((h.SAND, h.START), (h.WATER, h.START))):
            with self.assertRaises(ValueError):
                h.Hourglass(particles)


if __name__ == '__main__':
    unittest.main()
