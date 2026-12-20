"""Lightweight 106 checks on saved survey data and synthetic frame metadata only."""
from fractions import Fraction
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import select106 as s


class LeaperWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cuts = s.prepare()
        cls.data = s.read(s.CONTACTS)
        cls.pts = cls.data['packetPts']
        cls.samples = [p for page in cls.data['pages'] for p in page['ptsRgb']]
        cls.candidate = s.read(s.STUDY)['studyWindows'][0]

    def test_observed_endpoints_and_detail_marks(self):
        self.assertEqual([(key, c['startPts'], c['lastPts'], c['stopPts'], len(c['pts']),
                           len(c['anchors'])) for key, c in self.cuts.items()],
                         [('G1', 65816, 68802, 68819, 180, 3),
                          ('G2', 51885, 54371, 54388, 150, 3),
                          ('G3', 41892, 49082, 49099, 432, 8)])
        self.assertEqual(len({t for c in self.cuts.values() for t in c['pts']}), 762)
        for cut in self.cuts.values():
            first, stop = cut['firstFrame'], cut['endExclusive']
            self.assertEqual(cut['pts'], self.pts[first:stop])
            self.assertEqual(cut['end']*1000, self.pts[stop])
            self.assertEqual(cut['detailIndices'][0], 0)
            self.assertEqual(cut['detailIndices'][-1], len(cut['pts'])-1)
            self.assertEqual(len(set(cut['detailIndices'])), 12)
            self.assertTrue(all([t, h] in self.samples for t, h in cut['anchors']))
            self.assertEqual({b-a for a, b in zip(cut['pts'], cut['pts'][1:])}, {16, 17})

    def test_clock_and_overview_mutation(self):
        pts = self.pts.copy()
        pts[3111] += 1
        self.assertRaises(ValueError, s.audit, dict(self.data, packetPts=pts))
        pages = self.data['pages'].copy()
        pages[-1] = dict(pages[-1], ptsRgb=pages[-1]['ptsRgb'][:-1])
        self.assertRaises(ValueError, s.audit, dict(self.data, pages=pages))
        self.assertRaises(ValueError, s.audit, dict(self.data, pages=pages[::-1]))

    def test_bad_bounds_crop_and_anchor(self):
        for change in (dict(first=s.GUARD-1), dict(stop=len(self.pts)-s.GUARD+1),
                       dict(first=4125), dict(first=True), dict(stopPts=68802),
                       dict(viewport=[842, 0, 1080, 1080]), dict(viewport=[0, 0, 1080, 720]),
                       dict(viewport=[351, -2, 1080, 1080]), dict(anchorPts=[])):
            self.assertRaises(ValueError, s.window, self.pts, self.samples, dict(self.candidate, **change))
        for j in (3945-s.GUARD, 3944, 3945, 3950, 4124, 4125, 4125+s.GUARD-1):
            pts = self.pts.copy()
            pts[j] = pts[j-1]
            self.assertRaises(ValueError, s.window, pts, self.samples, self.candidate)

    def test_decoder_must_reach_both_handles_in_order(self):
        for cut in self.cuts.values():
            times = cut['before'] + cut['pts'] + cut['after']

            def checked(stamps, base=Fraction(1, 1000)):
                stream = (SimpleNamespace(pts=t, time_base=base) for t in stamps)
                return [frame.pts for frame in s.checked_frames(stream, cut)]

            self.assertEqual(checked([0, *times, times[-1]+16]), cut['pts'])
            self.assertRaises(ValueError, checked, times, Fraction(1, 60))
            for j in (0, s.GUARD-1, s.GUARD, len(times)//2, len(times)-s.GUARD, len(times)-1):
                self.assertRaises(ValueError, checked, times[:j]+times[j+1:])
                self.assertRaises(ValueError, checked, times[:j]+[None]+times[j+1:])
            self.assertRaises(ValueError, checked, times[:40]+times[39:])

    def test_metadata_mode_never_calls_decoder_or_reserve(self):
        with patch.object(s, 'prepare', return_value=self.cuts), patch.object(s, 'reserve') as guard, \
                patch.object(s.survey.av, 'open') as opened, patch('builtins.print'):
            s.run()
            guard.assert_not_called()
            opened.assert_not_called()


if __name__ == '__main__':
    unittest.main()
