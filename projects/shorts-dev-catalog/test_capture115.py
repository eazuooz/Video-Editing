"""In-memory guard and lock checks only. Never start Unity or acquire a lease."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import capture115 as c


class Coverage(unittest.TestCase):
    def test_only_known_trials_exempt(self):
        for name in c.ENTRY:
            pilot = c.poses.BANKS[name]
            other = 'drop115' if name == 'sand115' else 'sand115'
            existing = [pilot, pilot+'-attempt.json', pilot+'.jsonl', pilot+'-check.json',
                        name+'-worker.guard', name+'-lesson-v2.json', other+'-abcdef1234567890']
            self.assertEqual(c.previous(name, existing), [])
            for suffix in ('', '.log', '.txt', '.jsonl', '-attempt.json', '-child.json', '-exit.json'):
                item = name+'-b84c9523cacdfe12'+suffix
                self.assertEqual(c.previous(name, existing+[item]), [item])
        with self.assertRaises(ValueError):
            c.previous('sand114', [])

    def test_plan_before_and_after_lock(self):
        lesson = dict(inputs={})
        plan = dict(status='locked', n=115)
        bridge = dict(planSha=c.bind.signature(plan), lessonSha=c.prep.PIN, experiments={'D1': []})
        location = Mock()
        with patch.object(c, 'scope'), patch.object(c.bind, 'PLAN', location), \
             patch.object(c.bind, 'documents', return_value={location: plan, c.bind.PILOT: bridge}), \
             patch.object(c.bind, 'inspect_locked', return_value=dict(planSha=bridge['planSha'])), \
             patch.object(c.prep, 'document', return_value=(lesson, c.prep.PIN)), \
             patch.object(c.poses, 'plan', return_value={'banks': {}}), \
             patch.object(c, 'read', return_value=bridge), \
             patch.object(c, 'sha', side_effect=lambda path: c.bind.signature(plan if path is location else bridge)):
            location.exists.return_value = False
            before = c.layout()
            location.exists.return_value = True
            self.assertEqual(c.layout(), before)
            bridge['planSha'] = 'changed'
            with self.assertRaisesRegex(ValueError, 'Different'):
                c.layout()

    def test_scope_and_native_guard(self):
        with patch.object(c, 'read', return_value={'newReady': [], 'remaining': [115]}), \
             patch.object(c, 'excluded', return_value={}), self.assertRaisesRegex(ValueError, 'queue'):
            c.scope()
        g = Mock()
        g.psutil.process_iter.return_value = [SimpleNamespace(info={'name': 'UnrealEditor.exe'})]
        with patch.object(c.native, 'ready') as check, self.assertRaisesRegex(ValueError, 'editor'):
            c.ready(g, {})
        check.assert_called_once_with(g, {})

    def test_changed_png_is_held(self):
        cfg = dict(bank='drop115', trace='good', prop='good', reuse=[dict(pngSha='expected')])
        active = Mock()
        with patch.object(c.bind, 'local', side_effect=lambda path, _: path), \
             patch.object(c, 'sha', side_effect=lambda p: 'other' if Path(p).suffix == '.png' else 'good'), \
             self.assertRaisesRegex(ValueError, 'PNG'):
            c.pilot_files(cfg, active)
        active.assert_called_once()


if __name__ == '__main__':
    unittest.main()
