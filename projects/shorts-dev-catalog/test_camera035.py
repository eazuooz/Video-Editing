"""Regression tests for the storyboard and the paired camera experiment, without Unity."""
import hashlib
import json
import unittest
import score035 as rig
from series import P, read, sha


class CameraComparison(unittest.TestCase):
    def test_every_reference_section_points_to_the_shots_used(self):
        receipt = read(P / 'trials/035-shot-map.json')
        path = P / 'drafts/035-shot-map.json'
        self.assertEqual(sha(path), receipt['plan'])
        plan = read(path)
        sections = plan['refmap']['A29']
        self.assertEqual(len(sections), len(receipt['sections']))
        by_id = {line['id']: line['shot'] for line in plan['lines']}
        mentioned = []
        for label, section in zip(sections, receipt['sections'], strict=True):
            mentioned.extend(section['cues'])
            self.assertEqual({by_id[i] for i in section['cues']}, set(section['shots']))
            for shot in section['shots']:
                self.assertIn(shot, label.split('·')[0])
        self.assertEqual(sorted(mentioned), sorted(by_id))

    def test_equal_width_and_clock_are_preserved_in_pilot(self):
        data = read(P / 'trials/035-camera-motion.json')
        rows = list(rig.pilot_rows())
        self.assertEqual(data['samples'], len(rows))
        for row in rows:
            self.assertEqual(row['width'], 12)
            if row['view'] == 1:
                self.assertAlmostEqual(row['bike'], row['speed'] * row['tick'] / 60)
                self.assertEqual(row['bike'], row['upper'])
        blob = ''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in rows)
        self.assertEqual(hashlib.sha256(blob.encode()).hexdigest(), data['score'])

    def test_touch_is_earlier_than_first_covered_pixel_centre(self):
        observed = rig.verify()
        for width in (375, 1080):
            self.assertEqual(rig.column(18, rig.ride(1, 90)['lower'], width), width)
            self.assertEqual(observed[f'6mps-{width}px'], [121, 91])
            self.assertEqual(observed[f'9mps-{width}px'], [81, 61])
