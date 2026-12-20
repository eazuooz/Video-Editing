"""Check the 110 shortlist against already stored metadata and a single JPEG."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from PIL import Image

import survey110 as s


class SurveyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = s.read(s.RESULT)
        cls.lead = s.read(s.P/'trials/110-lead.json')
        source, = cls.lead['gameCandidates']
        cls.window = source['searchWindows'][0]
        cls.sheet = (s.D/source['survey']).with_suffix('.jpg')
        cls.log = s.read(s.D/source['survey'])

    def test_existing_record_and_no_video_access(self):
        original = Path.open
        reads = []

        def guard(path, mode='r', *args, **kwargs):
            self.assertIn(mode, ('r', 'rb'))
            self.assertIn(path.suffix, ('.jpg', '.py', '.json'))
            if path.suffix == '.jpg':
                self.assertEqual(path, self.sheet)
            reads.append(path)
            return original(path, mode, *args, **kwargs)

        with patch.object(Path, 'open', guard):
            report = s.check_record()
        self.assertIn(self.sheet, reads)
        self.assertEqual(report, self.record)
        self.assertEqual(len(report['excluded']), 10)
        self.assertEqual({r['n'] for r in report['excluded']}, {24, 85})
        self.assertEqual(sum(r['frames'][1]-r['frames'][0] for r in report['excluded']), 3399)

    def test_actual_sheet_anchors_and_relative_locations(self):
        first, last = self.record['candidates']
        self.assertEqual([a['pts'] for a in first['anchors']], [313344, 332544, 351744])
        self.assertEqual([a['pts'] for a in last['anchors']], [678144, 697344, 716544, 735744, 754944])
        for a in first['anchors']:
            self.assertLess(a['areas']['orange']['box'][3], a['areas']['water']['box'][1])
        for a in last['anchors']:
            self.assertLess(a['areas']['disc']['box'][3], 97)
        for pick in (first, last):
            self.assertFalse(pick['confirmed'])
            self.assertGreater(pick['gapBefore'], 0)
            self.assertGreater(pick['gapAfter'], 0)
            self.assertEqual([s.frame_at(x) for x in pick['seconds']], pick['frames'])
            self.assertEqual([f*256 for f in pick['frames']], pick['nominalPtsBounds'])
            for old in self.record['excluded']:
                a, b = old['frames']
                self.assertTrue(pick['frames'][0] >= b or pick['frames'][1] <= a)

    def test_reject_unverified_sheet_and_off_grid_time(self):
        for key, value in (('file', 'other'), ('sheet', 'other'), ('scale', '1/90000'), ('continuous', True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                s.check_sheet(dict(self.log, **{key: value}), self.sheet, self.log['sheet'])
        bad = copy.deepcopy(self.log)
        bad['times'][17]['pts'] += 1
        with self.assertRaises(ValueError):
            s.check_sheet(bad, self.sheet, self.log['sheet'])
        with self.assertRaises(ValueError):
            s.frame_at(21.651)
        with self.assertRaises(ValueError):
            s.checksum(Path('never-open.mp4'))

    def test_one_frame_overlap_is_excluded_and_adjacent_is_valid(self):
        old = self.record['excluded']
        pick = s.PICKS['G1']
        for interval in ([1208, 1210], [1412, 1414], [1210, 1220]):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                s.candidate(self.window, pick, old+[dict(frames=interval)], self.log, None)
        with Image.open(self.sheet) as image:
            result = s.candidate(self.window, pick, old+[dict(frames=[1413, 1414])], self.log, image)
        self.assertEqual(result['gapAfter'], 0)

    def test_lost_anchor_cropped_detail_and_outside_lead(self):
        old = self.record['excluded']
        for first in (1154, 1225):
            pick = (first, *s.PICKS['G1'][1:])
            with self.assertRaises(ValueError):
                s.candidate(self.window, pick, old, self.log, None)
        first, second = self.record['candidates']
        for x, window in ((0, first), (840, second), (541, first), (-2, second)):
            with self.assertRaises(ValueError):
                s.crop_check(x, window['anchors'])


if __name__ == '__main__':
    unittest.main()
