"""Small metadata and synthetic-clock tests. Never reserve, decode, or create media."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import select103 as s


class FlightWindows(unittest.TestCase):
    def test_pinned_survey_and_original(self):
        shots = s.prepare()
        self.assertEqual(list(shots), ['G1', 'G2', 'G3'])
        self.assertEqual([(r['start'], r['end'], len(r['pts']), len(r['anchors']))
                          for r in shots.values()],
                         [(154.9, 158.4, 105, 7), (204.8, 207.8, 90, 6), (241, 245, 120, 8)])
        self.assertEqual(sum(len(p['decodedPts']) for p in s.read(s.CONTACTS)['pages']), 2160)
        for shot in shots.values():
            self.assertEqual(shot['pts'], list(range(shot['firstFrame']*3000, shot['endExclusive']*3000, 3000)))
            self.assertTrue(all(t in shot['pts'] for t, _ in shot['anchors']))
            self.assertEqual(shot['probes'][0][0], shot['probes'][1][0])
            x, y, w, h = shot['viewport']
            self.assertTrue(y > 145 and y+h < 890 and x+w//2 == 960 and w == h)
            self.assertTrue(all(x+4 <= u < x+w-4 and y+4 <= v < y+h-4 for u,v in shot['probes']))

    def test_all_actual_discontinuities_and_neighbors_rejected(self):
        for page in s.read(s.CONTACTS)['pages']:
            for position, _ in page['offGrid']:
                # Cover a bad source time with a candidate, even at the page boundary.
                first = max(0, min(position-45, 270))
                with self.assertRaises(ValueError):
                    s.window(page, first, first+90)
        page = s.read(s.CONTACTS)['pages'][2]
        # A strict 205..208 selection is itself monotone but too close to a duplicate.
        r = page['decodedPts'][120:210]
        self.assertTrue(all(b-a == s.STEP for a,b in zip(r, r[1:])))
        with self.assertRaisesRegex(ValueError, 'Discontinuous'):
            s.window(page, 120, 210)

    def test_window_and_anomaly_records_fail_closed(self):
        for a,b in ((5,94), (5,126), (4,100), (263,356)):
            with self.assertRaises(ValueError):
                s.window({'start': 0, 'decodedPts': list(range(0, 360*s.STEP, s.STEP))}, a, b)
        page = s.read(s.CONTACTS)['pages'][0]
        for index in (112, 150, 226, 299):
            raw = page['decodedPts'].copy()
            raw[index] = raw[145]  # Last case duplicates an interior value from outside both guards.
            with self.assertRaises(ValueError):
                s.window(dict(page, decodedPts=raw), 117, 222)
            with self.assertRaises(ValueError):
                s.audit_page(dict(page, decodedPts=raw))

    def test_decode_order_guards_using_synthetic_frames(self):
        source = list(range(0, 120*s.STEP, s.STEP))
        expected = source[10:100]

        def timestamps(values):
            frames = (SimpleNamespace(pts=t) for t in values)
            return [frame.pts for frame in s.checked_frames(frames, expected)]

        self.assertEqual(timestamps(source), expected)
        for index in (5, 9, 10, 54, 99, 100, 104):
            for delta in (-s.STEP, s.STEP, -2*s.STEP):
                times = source.copy()
                times[index] += delta
                with self.assertRaises(ValueError):
                    timestamps(times)
        with self.assertRaises(ValueError):
            timestamps(source[:104])

    def test_default_never_enters_resource_guard(self):
        with patch.object(s, 'prepare', return_value={}), patch.object(s, 'reserve') as guard:
            s.run()
            guard.assert_not_called()


if __name__ == '__main__':
    unittest.main()
