"""Tiny in-memory checks. No pilot media access or output."""
import unittest

import poses115 as p


def simulated(name):
    rows = list(p.MODELS[name].pilot())
    # Stable dummy digests stand for native pixels of equal draw states.
    keys = {}
    frames = [dict(pose=row, pngSha=keys.setdefault(p.visual_key(row), len(keys))) for row in rows]
    requests = list(dict.fromkeys((r['id'], r['id'], r['view']) for r in rows))
    return frames, requests


class Poses(unittest.TestCase):
    def test_tick_coverage(self):
        for name, expected, signature in (
            ('sand115', (2257, 169, 1000, 1088, 0),
             'ab8d305d955c64c9b93936bbe0fd88448c5b67f2f2c8f0031de0a9a87d380aea'),
            ('drop115', (244, 54, 123, 67, 0),
             '8dd8e06682fff3696a14efb53dc27b1165ae611c93969c449904eccdfa5bad8a')):
            frames, requests = simulated(name)
            bank = p.cover(name, frames, requests)
            self.assertEqual(tuple(bank['counts'].values()), expected)
            self.assertEqual(bank['scoreSha'], signature)
            for cue, model, _ in requests:
                route = bank['route'][str(cue)]
                self.assertEqual(len(route), 61)
                for tick, (source, index) in enumerate(route):
                    row = frames[index]['pose'] if source == 'pilot' else bank['poses'][index]
                    want = p.MODELS[name].pose(model, tick)
                    self.assertEqual(p.visual_key(row), p.visual_key(want))
            for i, f in enumerate(frames):
                row = f['pose']
                self.assertEqual(bank['route'][str(row['id'])][row['tick']], ('pilot', i))

    def test_drop_marks_and_narration_anchors(self):
        frames, requests = simulated('drop115')
        route = p.cover('drop115', frames, requests)['route']
        self.assertEqual(route['14'][48], ('pilot', 46))
        self.assertEqual(route['15'][36], ('pilot', 51))
        for cue, changes in [('12', [12, 24, 36, 48]), ('15', [12, 24, 36])]:
            for t in changes:
                self.assertNotEqual(route[cue][t-1], route[cue][t])
        self.assertEqual(route['15'][36], route['15'][37])
        self.assertNotEqual(p.visual_key(p.score115.pose(12, 0)), p.visual_key(p.drop115.pose(12, 0)))

    def test_conflicting_hold_or_wrong_view_fails(self):
        frames, requests = simulated('drop115')
        frames[-1]['pngSha'] = 'other'
        with self.assertRaisesRegex(ValueError, 'disagree'):
            p.cover('drop115', frames, requests)
        frames, requests = simulated('drop115')
        requests[0] = (16, 12, 4)
        with self.assertRaisesRegex(ValueError, 'view'):
            p.cover('drop115', frames, requests)


if __name__ == '__main__':
    unittest.main()
