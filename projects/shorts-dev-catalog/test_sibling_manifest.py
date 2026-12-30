"""In-memory regressions. No production media or board is created or changed."""
import unittest
from unittest.mock import patch

import sibling_manifest as audit


class Timeline(unittest.TestCase):
    def setUp(self):
        self.plan = dict(shots={'G': {'type': 'game'}, 'D': {'type': 'demo'}}, lines=[
            dict(id=1, shot='G', ko='{p|차}가 와요.', en='A car!'),
            dict(id=2, shot='D', ko='멈춰요.', en='Stop.'),
        ])
        shots = [dict(shot='G', a=0, b=31, type='game'), dict(shot='D', a=31, b=60, type='demo')]
        self.record = dict(frames=60, seconds=1, shots=shots, cues=2, takes=2, gameShare=0.5167)
        self.edit = dict(frames=60, shots=shots, cues=[
            dict(id=1, shot='G', a=0, b=31), dict(id=2, shot='D', a=31, b=60)])
        template = ('1\n00:00:00,000 --> 00:00:00,517\n{}\n\n'
                    '2\n00:00:00,517 --> 00:00:01,000\n{}\n')
        self.text = {'ko.srt': template.format('차가 와요.', '멈춰요.'),
                     'en.srt': template.format('A car!', 'Stop.')}

    def check(self):
        audit.check_timeline(self.plan, self.record, self.edit, self.text)

    def test_subtitles_use_rounded_frame_edges_and_visible_text(self):
        self.check()
        self.text['ko.srt'] = self.text['ko.srt'].replace('멈춰요.', '달려요.')
        with self.assertRaisesRegex(ValueError, 'ko cue'):
            self.check()

    def test_wrong_second_language_clock(self):
        self.text['en.srt'] = self.text['en.srt'].replace('517', '518')
        with self.assertRaisesRegex(ValueError, 'en cue'):
            self.check()

    def test_one_frame_gap(self):
        self.edit['cues'][1]['a'] += 1
        with self.assertRaisesRegex(ValueError, 'cue timing'):
            self.check()

    def test_swapped_demo(self):
        self.plan['shots']['D']['type'] = 'game'
        with self.assertRaisesRegex(ValueError, 'shot map'):
            self.check()


class Catalog(unittest.TestCase):
    def test_bad_scope_and_duplicate_fields(self):
        for ids in ([12], [205], [117, 117], ['117'], [117.0]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                audit.numbers_in_scope(ids)
        with self.assertRaisesRegex(ValueError, 'duplicate key'):
            audit.unique([('n', 117), ('n', 118)])

    def test_duplicate_video_invalidates_both_rows(self):
        rows = {str(n): dict(n=n, holds=[], files={'captioned.mp4': 'same'}) for n in (117, 118)}
        audit.finalize(rows)
        for row in rows.values():
            self.assertFalse(row['verified'])
            self.assertFalse(row['links'])

    def test_crossed_review_file(self):
        report = dict(checks=[dict(checkId=k, status='pass') for k in audit.CHECKS],
                      humanListening='pending', captionedSha='earlier')
        report['checks'][0]['evidence'] = {'captioned.mp4': {}}
        with self.assertRaisesRegex(ValueError, 'review hash'):
            audit.check_review({'files': {'captioned.mp4': 'current'}}, {}, report, None)

    def test_plan_drift_and_review_boundaries(self):
        ids = (101, 117, 128, 193)
        entries = {n: dict(code='B', refs=['B']) for n in ids}
        scope = entries, {101: entries[101]}, {n: entries[n] for n in ids[1:]}, set(ids), [113, 117, 128, 130, 193]

        def package(row, old):
            n = row['n']
            row.update(files={name: str(n) + name for name in audit.FILES}, recordedPlanSha='record',
                       planSha='changed' if n == 193 else 'record', editPlanSha='changed' if n == 128 else 'record')
            audit.compare_plan(row)

        with patch.object(audit, 'scope', return_value=scope), patch.object(audit, 'audit_package', package):
            result = audit.scan()
        self.assertEqual(result['summary']['pendingWithoutRecord'], [113, 130])
        self.assertEqual(result['summary']['verified'], [101, 117])
        self.assertTrue(result['rows']['101']['historical'])
        self.assertFalse(result['rows']['117']['historical'])
        self.assertEqual(result['rows']['128']['holds'], ['edit planSha differs from record'])
        self.assertEqual(result['rows']['193']['holds'], ['planSha differs from record'])
        self.assertFalse(any(row['reviewComplete'] for row in result['rows'].values()))


if __name__ == '__main__':
    unittest.main()
