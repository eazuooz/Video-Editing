"""CPU replay of the failed observations, plus independent orientation tests."""
import csv
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import guide110_v2 as guide
import pilot110_v2 as p
from test_pilot110 import synthetic


def calibrated(shot, flip):
    samples = synthetic(shot)
    for row in samples:
        row.update(flipped=flip, rawY=1079-row['y'] if flip else row['y'], otherDepth=6.)
    return samples


class Upright(unittest.TestCase):
    def test_distinct_path_identical_score(self):
        with patch.object(p.subprocess, 'Popen', side_effect=AssertionError), \
                patch.object(p, 'reserve', side_effect=AssertionError), \
                patch.object(p, 'write_once', side_effect=AssertionError):
            key, cfg, _, score = p.prepare()
        self.assertNotEqual(key, p.previous)
        self.assertFalse(set(p.staged) & set(p.v1.staged))
        self.assertEqual(cfg['count'], 108)
        self.assertEqual([json.loads(row) for row in score.splitlines()], list(p.pilot()))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(cfg['phoneWidth'], 375)

    def test_bad_source_aborts_before_staging(self):
        with patch.object(p, 'prepare', side_effect=ValueError('guard')), \
                patch.object(p, 'write_once') as write, patch.object(p, 'guard') as guard:
            with self.assertRaises(ValueError):
                p.capture()
            write.assert_not_called()
            guard.assert_not_called()

    def test_opaque_edge_sample_in_moving_grid(self):
        # At 75% insertion z=3.75 is exactly on the tip of the opaque plank.
        ray = p.ref.march((0, 1/128, 1), plank=False)
        point = ray.samples[7]
        self.assertAlmostEqual(point.window[0], -.9)
        self.assertFalse(p.open_sample(point, .75))
        self.assertTrue(p.open_sample(point, .74999))
        self.assertFalse(p.open_sample(point, .75001))
        self.assertEqual(p.along((0, 1/128, 1), 1, .75, 6)[0], 1 << 8)
        uv = p.ref.pixel_uv(539, 539)
        captured = .0145948147
        self.assertGreater(abs(p.v1.volume(uv, 6, 64, .75).scattered-captured), .013)
        self.assertLess(abs(p.volume(uv, 6, 64, .75).scattered-captured), .00002)

    def test_both_possible_render_origins(self):
        for shot in (p.pose(4, 30), p.pose(37, 60), p.pose(51, 30), p.pose(54, 30)):
            for flip in (0, 1):
                data = p.match_trace(shot, 0, calibrated(shot, flip))
                self.assertEqual(data['flipped'], bool(flip))
                self.assertLess(data['barrelDepth'], data['mirrorDepth'])

    def test_mirrored_or_inconsistent_measurements_fail(self):
        s = p.pose(4, 30)
        for i, k, v in ((4, 'rawY', 321), (0, 'flipped', 0), (4, 'depth', 6),
                        (4, 'otherDepth', 3), (1, 'flipped', 2), (1, 'y', 431)):
            trace = calibrated(s, 1)
            trace[i][k] = v
            with self.assertRaises(ValueError, msg=k):
                p.match_trace(s, 0, trace)

    def test_v1_must_still_be_rejected(self):
        prior = p.read(p.root/('attic110-'+p.previous+'-check.json'))
        trace = Path(prior['capture'])/'trace.csv'
        self.assertEqual(p.sha(trace), prior['trace'])
        with trace.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 540)
        for i, shot in enumerate(p.pilot()):
            probes = rows[i*5:i*5+5]
            # Test only the prior numeric values. Supply synthetic orientation
            # metadata to get past that guard and expose the wrong first surface.
            for sample in probes:
                sample.update(flipped=0, rawY=sample['y'], otherDepth=6)
            self.assertEqual(float(probes[-1]['depth']), 6.)
            with self.assertRaisesRegex(ValueError, "barrel.*unexpected first surface"):
                p.match_trace(shot, i, probes)

    def test_sheet_coverage_and_guide_bounds(self):
        samples = list(p.pilot())
        self.assertEqual({samples[i]['view'] for i in guide.KEYS}, set(range(1, 13)))
        self.assertIn(101, guide.KEYS)
        for s in samples:
            for line in guide.caption(s):
                self.assertLessEqual(guide.font(17).getlength(line), 351, line)
            for name, colour, x, y, r, threshold in guide.marks(s):
                self.assertGreaterEqual(min(x, y, 1080-x, 1080-y), r, name)
                self.assertGreater(threshold, 0)
        self.assertEqual(len(list(guide.marks(p.pose(18, 30)))), 6)
        for i, colour in ((50, 'gold'), (53, 'cyan')):
            marks = list(guide.marks(p.pose(i, 30)))
            self.assertEqual([m[1] for m in marks], [colour]*12)


if __name__ == '__main__':
    unittest.main()
