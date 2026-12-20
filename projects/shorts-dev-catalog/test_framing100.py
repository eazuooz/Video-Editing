"""Read-only checks. No video open, panel rendering or filesystem writes."""
import copy
import unittest
from unittest.mock import patch

import framing100 as f


class Framing100(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = f.read(f.RECEIPT)
        cls.limits = f.read(f.rush.CONTACT)

    def test_pinned_inputs_without_rendering(self):
        with patch('av.open', side_effect=AssertionError), \
             patch.object(f, '_panel', side_effect=AssertionError), \
             patch.object(f.rush, 'reserve', side_effect=AssertionError):
            rows, limits, _, clock = f._inputs(self.game)
        self.assertEqual(clock['scale'], 1000)
        self.assertEqual(limits, self.limits)
        self.assertEqual(len(rows), 204)
        self.assertEqual(len(set(e.pts for e in rows)), 204)
        self.assertEqual([n for r in rows for n in (r.frame, r.frame+1)],
                         [*range(1018, 1222), *range(2918, 3122)])
        self.assertEqual([(r.shot, r.pts) for r in rows],
                         [(g, pts) for g in ('G2', 'G3') for pts in limits['shots'][g]['pts']])
        self.assertEqual(self.game, f.read(f.RECEIPT))

    def test_rejects_changed_pair_timing_crop_and_audio(self):
        for field, value in (('frame', -1), ('id', 10), ('sourceIndex', 8), ('sourcePts', 0),
                             ('detailBox', [0, 0, 9, 9]), ('sha256', '0'*64)):
            game = copy.deepcopy(self.game)
            next(r for r in game['frames'] if r['frame'] == 3015)[field] = value
            with self.assertRaises(ValueError):
                f.exposures(game, self.limits)
        for prop, value in (('originalAudio', True), ('speed', .5), ('outputRate', '30/1')):
            wrong = dict(self.game, decision=dict(self.game['decision'], **{prop: value}))
            with self.assertRaises(ValueError):
                f.exposures(wrong, self.limits)

    def test_markers_and_same_source_rectangle(self):
        for g in self.limits['shots']:
            prev = None
            for j in range(102):
                box = f.box_for(g, j)
                if g not in ('G2', 'G3'):
                    self.assertEqual(box, f.focus.box_for(100, g, j))
                    continue
                l, t, r, b = box
                self.assertTrue(0 <= l < r <= 1920 and 0 <= t < b <= 1080)
                self.assertEqual((r-l, b-t), (1066, 572) if g == 'G2' else (574, 308))
                self.assertEqual((r-l)*440, (b-t)*820)
                for x, y, dx, dy in f.corners(box):
                    self.assertLessEqual(abs(x-108-(l if dx == 1 else r)*.4), .50001)
                    self.assertLessEqual(abs(y-58-(t if dy == 1 else b)*.4), .50001)
                    self.assertTrue(108 <= x+dx*28 < 876 and 58 <= y+dy*23 < 490)
                if prev:
                    self.assertLessEqual(max(abs(a-b) for a, b in zip(prev, box)), 7)
                prev = box
        for j in (-1, 102, 10.5, True):
            with self.assertRaises(ValueError):
                f.box_for('G3', j)

    def test_landing_keeps_road_below_truck(self):
        # Conservative approximate lower tyre edges at the 12 historical
        # 512x288 G2-wide.jpg samples. Space below these is actual road.
        ids = self.limits['shots']['G2']['detailIndices']
        bottoms = (215, 205, 212, 215, 228, 231, 230, 237, 252, 242, 240, 234)
        for j, py in zip(ids, bottoms, strict=True):
            self.assertGreater(f.box_for('G2', j)[3]-py*3.75, 75)
        # Endpoints and 'touch down' interval from the full 768x432 view.
        for j, edge in ((0, 393), (44, 405), (52, 402), (59, 401), (101, 406)):
            self.assertGreater(f.box_for('G2', j)[3]-(edge-58)/.4, 77)

    def test_approaching_wheel_stays_inside_detail(self):
        # Approximate hub X and contact Y in each 512x288 G3-wide.jpg tile.
        ids = self.limits['shots']['G3']['detailIndices']
        landmarks = ((266, 188), (263, 191), (258, 196), (255, 201), (253, 209), (252, 216),
                     (251, 226), (252, 234), (257, 243), (266, 253), (279, 266), (293, 275))
        for j, (x, y) in zip(ids, landmarks, strict=True):
            l, t, r, b = f.box_for('G3', j)
            self.assertLess(abs((l+r)/2-3.75*x), 48)
            self.assertGreater(b-3.75*y, 47)
            self.assertGreater(3.75*y-t, 150)
        # Line 23 '앞쪽을 자세히 보세요' spans master 3005..3076.
        # Read the tyre bottom in the upper 768x432 panel. The old crop
        # loses it mid-line and the new one also keeps the exit in frame.
        for n, y in ((3014, 384), (3032, 398), (3058, 420), (3120, 477)):
            j = (n-2918)//2
            contact = (y-58)/.4
            self.assertLess(f.focus.box_for(100, 'G3', j)[3], contact)
            self.assertGreater(f.box_for('G3', j)[3]-contact, 30)

    def test_preserves_existing_attempts(self):
        with patch.object(f, '_inputs', side_effect=AssertionError):
            with self.assertRaises(FileExistsError):
                f.build(f.RECEIPT.parent, self.game)


if __name__ == '__main__':
    unittest.main()
