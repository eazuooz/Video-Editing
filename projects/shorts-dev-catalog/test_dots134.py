"""CPU checks for the 60 Hz paper-and-ink experiment."""
import json
import unittest
from math import hypot

import dots134 as d


class PrinterTest(unittest.TestCase):
    def test_report_native_and_reproducible(self):
        result = d.report()
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(d.report(), result)
        self.assertFalse(result['gameInternals'])
        self.assertFalse(result['measuredTime'])
        self.assertEqual((result['hz'], result['sheets'], result['dotsPerSheet']), (60, 5, 20))

    def test_all_counts_recomputed_from_printed_coordinates(self):
        expected = dict(fixed0=(20, 2), changed0=(17, 3),
                        fixed75=(74, 9), changed75=(26, 3),
                        fixed100=(100, 36), changed100=(31, 10),
                        recalibrated=(100, 36), dry=(20, 5), noSpread100=(100, 100),
                        short=(24, 2), full=(95, 14))
        stats = d.report()['cases']
        self.assertEqual(set(stats), set(expected))
        for case, (large, small) in expected.items():
            with self.subTest(case=case):
                rows = stats[case]['bySheet']
                self.assertEqual(len(rows), 5)
                for sheet, row in enumerate(rows):
                    marks = d.trial(case, sheet)
                    radii = [hypot(m['x'], m['z']) for m in marks]
                    self.assertEqual(row, dict(total=20, large=sum(r <= 6 for r in radii),
                                               small=sum(r <= 1.2 for r in radii)))
                    self.assertLess(max(radii), d.PAPER/2)
                self.assertEqual((large, small),
                                 (sum(r['large'] for r in rows), sum(r['small'] for r in rows)))
                self.assertEqual((stats[case]['total'], stats[case]['large'], stats[case]['small']),
                                 (100, large, small))

    def test_tied_boundary_and_overlapping_dots(self):
        self.assertTrue(d.inside(3, -4, 5))
        self.assertFalse(d.inside(3, -4.0001, 5))
        final = d.frame(d.trial('noSpread100'), 200)
        self.assertEqual({(m['x'], m['z']) for m in final['dots']}, {(0, 0)})
        self.assertEqual((final['total'], final['large'], final['small']), (20, 20, 20))

    def test_same_dry_run_distinct_ink_paired_across_conditions(self):
        dry = d.trial('dry')
        patterns = set()
        for s in range(5):
            reference = d.trial('fixed0', s)
            patterns.add(tuple(tuple(m['scatter']) for m in reference))
            for mark, centre in zip(reference, dry):
                self.assertEqual(mark['drift'], centre['drift'])
                self.assertLessEqual(hypot(*mark['scatter']), 2)
            for case, opts in d.CASES.items():
                for mark, pair in zip(d.trial(case, s), reference):
                    ink = pair['scatter'] if opts.get('spread', True) else [0, 0]
                    self.assertEqual(mark['scatter'], ink)
                    self.assertEqual([mark['x'], mark['z']],
                                     [x+dx for x, dx in zip(mark['center'], ink)])
        self.assertEqual(len(patterns), 5)

    def test_changed_directions_keep_distance_and_reuse_first_template(self):
        self.assertEqual(len(set(d.DIRECTIONS)), 5)
        self.assertEqual(d.DIRECTIONS[0], (1, 0))
        for s in range(5):
            for i, (fixed, other, calibrated) in enumerate(zip(
                    d.trial('fixed100', s), d.trial('changed100', s), d.trial('recalibrated', s))):
                self.assertAlmostEqual(hypot(*fixed['drift']), hypot(*other['drift']))
                self.assertEqual(fixed['drift'] == other['drift'], s == 0 or i == 0)
                self.assertEqual(fixed['correction'], other['correction'])
                self.assertEqual(fixed['center'], [0, 0])
                self.assertEqual(other['center'] == [0, 0], s == 0 or i == 0)
                self.assertEqual(calibrated['center'], [0, 0])
                self.assertEqual((fixed['x'], fixed['z']), (calibrated['x'], calibrated['z']))

    def test_partial_cancels_three_quarters_of_centre_only(self):
        for m, p in zip(d.trial('fixed0'), d.trial('fixed75')):
            for before, after in zip(m['center'], p['center']):
                self.assertAlmostEqual(after, before/4)
            self.assertEqual(m['scatter'], p['scatter'])

    def test_geometric_exclusion_is_stronger_than_a_sample_miss(self):
        result = d.report()
        self.assertEqual(result['fixed0UnreachableFrom'], 6)
        self.assertAlmostEqual(result['centerRadiusAtCutoff'], hypot(8, 2.4))
        # Stamp 5 actually missed, but the edge of its possible ink disc overlaps.
        self.assertFalse(d.trial('fixed0')[4]['large'])
        self.assertLess(hypot(*d.trial('dry')[4]['center'])-d.SPREAD, d.LARGE)
        for s in range(5):
            for case in ('fixed0', 'changed0'):
                for m in d.trial(case, s)[5:]:
                    self.assertGreater(hypot(*m['center'])-d.SPREAD, d.LARGE)
                    self.assertFalse(m['large'])

    def test_each_contact_once_and_inclusive_last_tick(self):
        for case in d.CASES:
            run = d.trial(case)
            frames = d.trajectory(case)
            self.assertEqual(len(frames), d.duration(run)+1)
            self.assertEqual(frames[0]['dots'], [])
            self.assertEqual(frames[0]['y'], d.LIFT)
            self.assertEqual(frames[-1]['y'], d.LIFT)
            self.assertEqual(frames[-1]['total'], 20)
            self.assertEqual([r['tick'] for r in frames if r['contact']],
                             [m['tick'] for m in run])
            self.assertEqual([r['tick'] for r in frames if r['y'] == 0],
                             [m['tick'] for m in run])
            for m in run:
                n, t = m['number'], m['tick']
                self.assertEqual([r['total'] for r in frames[t-1:t+2]], [n-1, n, n])
                hit = frames[t]
                self.assertEqual(hit['contact'], n)
                self.assertEqual(hit['dots'][-1], m)
                self.assertEqual([hit['x'], hit['z']], m['center'])
                self.assertEqual(hit['step'], m['step'])

    def test_extra_rest_and_partial_return(self):
        for case, rest, starts, end in (
                ('fixed0', 0, [0, 4, 8, 12, 16], 200),
                ('short', 6, [0, 3, 6, 9, 12], 224),
                ('full', 24, [0]*5, 296)):
            run = d.trial(case)
            self.assertEqual([m['tick'] for m in run], [5+10*i+rest*(i//4) for i in range(20)])
            self.assertEqual([m['step'] for m in run[::4]], starts)
            self.assertEqual(d.duration(run), end)
            if rest:
                self.assertAlmostEqual(d.frame(run, 44)['step'], 3.9)
                for t in range(45, 45+rest):
                    row = d.frame(run, t)
                    self.assertEqual(row['phase'], 'return')
                    self.assertEqual(row['total'], 4)
                    self.assertAlmostEqual(row['step'], 4-(t-45)/6)
                self.assertEqual(d.frame(run, 45+rest)['contact'], 5)

    def test_invalid_requests(self):
        with self.assertRaises(ValueError):
            d.trial('unknown')
        for index in (-1, True, 1.1, 5):
            with self.assertRaises(ValueError):
                d.trial('fixed0', index)
        for tick in (-1, True, 0., 201):
            with self.assertRaises(ValueError):
                d.frame(d.trial('fixed0'), tick)


if __name__ == '__main__':
    unittest.main()
