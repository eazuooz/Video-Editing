"""Read-only preparation, simulated trace buffers, and launch refusal tests."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import capture116 as adapter
from field116_v2 import packet
import test_check_field116_v2 as synth


class Capture116(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = adapter.prepare()
        cls.key, cls.cfg, _, cls.settings = cls.job
        cls.batch = adapter.layout()

    def test_lesson_does_not_rewrite_pilot(self):
        lesson = adapter.lesson()
        self.assertEqual(lesson['lines'][11]['ko'], '이번엔 다 같이 움직여요.')
        self.assertEqual(lesson['lines'][11]['en'], 'Now they all move together.')
        old = adapter.read(adapter.P/'drafts/116-lesson-v2.json')
        self.assertEqual(old['lines'][11]['ko'], '이번엔 다 같이 숙여 볼게요.')
        self.assertNotEqual(old['lines'][11], lesson['lines'][11])
        self.assertEqual([x['id'] for x, y in zip(old['lines'], lesson['lines']) if x != y], [12])
        plan = dict(lesson, status='locked')
        del plan['code']
        adapter.compatible(lesson, plan)
        with self.assertRaisesRegex(ValueError, 'production plan'):
            adapter.compatible(lesson, dict(plan, lines=old['lines']))

    def test_requests_and_shader(self):
        self.assertEqual(self.key, adapter.digest(adapter.encoded(self.cfg))[:16])
        self.assertEqual(self.cfg['count'], 1141)
        self.assertEqual(self.cfg['routing'], adapter.digest(adapter.encoded(self.batch)))
        self.assertEqual(adapter.digest(self.settings['.f32']), adapter.checks.WIND)
        self.assertEqual(set(self.settings), {'.txt', '.jsonl', '.f32'})
        self.assertEqual(self.cfg['entry'], list(adapter.ENTRY))
        self.assertEqual(len(self.cfg['code']), 3)
        rows = self.settings['.jsonl'].splitlines()
        keys = set()
        for line, (s, t) in zip(rows, self.batch['requested'], strict=True):
            r = json.loads(line)
            self.assertEqual(r, packet(s, t))
            keys.add(adapter.native_key(r))
        self.assertEqual(len(keys), 1141)
        self.assertFalse(self.cfg['finalCapture'] or self.cfg['voiceTimed'])

    def test_reuse_matching_style_and_geometry(self):
        b = self.batch
        self.assertEqual(Counter(z['source'] for z in b['reuse']), {'v1':9, 'v2':33})
        self.assertTrue(all(z['shot'] in ('D8','D10') for z in b['reuse'] if z['source'] == 'v1'))
        _, reports = adapter.prep116.evidence()
        for s, slots in b['bindings'].items():
            for t, ptr in enumerate(slots):
                idx = ptr['frame']
                row = packet(s, t)
                if ptr['source'] == 'pilot':
                    ref = b['reuse'][idx]
                    parent = packet(ref['shot'], ref['tick'])
                    panels = reports[ref['source']]['checks'][ref['frame']]['panels']
                    adapter.prep116.guide.match(row, panels)
                else:
                    parent = packet(*b['requested'][idx])
                self.assertEqual(adapter.native_key(row), adapter.native_key(parent))
        route = b['bindings']
        self.assertEqual(route['D4'][::2], route['D5'][:31])
        self.assertEqual(route['D13'], route['D4']+route['D4'][-2::-1])
        self.assertEqual(route['D8'][-1], route['D9'][0])
        self.assertEqual(route['D9'][-1], route['D10'][0])
        self.assertNotEqual(route['D6'][90], route['D7'][90])

    def test_reject_changed_pilot_without_opening_image(self):
        with patch.object(adapter, 'sha', return_value='mismatch'):
            with self.assertRaisesRegex(ValueError, 'changed pilot'):
                adapter.pilot_files(self.cfg['reuse'], verify=True)

    def test_trace_supported_for_all_new_views(self):
        # JSON round trip converts the synthetic flag projections into plain numbers.
        seen = set()
        for i, (s, t) in enumerate(self.batch['requested']):
            row = packet(s, t)
            view = s, row['view'], row.get('phaseIndex')
            if view in seen:
                continue
            seen.add(view)
            headers = json.loads(json.dumps([synth.panel(i, row, j) for j in (0, 1)]))
            stream = BytesIO(b''.join(synth.corners(row, j) for j in (0, 1)))
            panels = adapter.checks.measure(i, row, headers, stream)
            adapter.prep116.guide.match(row, panels)
            self.assertEqual(stream.read(), b'')
        self.assertEqual(len(seen), 13)

    def test_mismatched_key_and_occupied_lease_never_stage(self):
        occupied = SimpleNamespace(LEASE=SimpleNamespace(exists=lambda: True))
        with patch.object(adapter, 'prepare', return_value=self.job), \
             patch.object(adapter, 'disk'), patch.object(adapter, 'fresh'), \
             patch.object(adapter, 'guard', return_value=occupied), \
             patch.object(adapter, 'reserve', side_effect=AssertionError), \
             patch.object(adapter.subprocess, 'Popen', side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, 'key'):
                adapter.capture('wrong')
            with self.assertRaisesRegex(ValueError, 'free resource'):
                adapter.capture(self.key)

    def test_prior_work_blocks_another_key(self):
        with patch.object(Path, 'glob', return_value=[adapter.W/'field116-v2-deadbeef12345678.jsonl']):
            with self.assertRaisesRegex(ValueError, 'previous'):
                adapter.fresh()

    def test_editor_recheck(self):
        process = SimpleNamespace(info={'name':'UnrealEditor.exe'})
        guard = SimpleNamespace(psutil=SimpleNamespace(process_iter=lambda names:[process]))
        with patch.object(adapter.native, 'ready') as original:
            with self.assertRaisesRegex(ValueError, 'editor'):
                adapter.ready(guard, {})
            original.assert_called_once_with(guard, {})


if __name__ == '__main__':
    unittest.main()
