"""Keep post-encode auditing separate from production."""
import unittest
from unittest.mock import patch

import staged100 as s


class StagedReview(unittest.TestCase):
    def test_restores_pilot_on_error(self):
        with patch.object(s,'staged'),patch.object(s.colour100,'select'):
            with self.assertRaisesRegex(RuntimeError,'stop'):
                with s.review():
                    self.assertIs(s.lock100.pilot100.inputs,s.inputs)
                    self.assertIsNot(s.lock100.pilot100,s.pilot100)
                    self.assertFalse(hasattr(s.lock100.pilot100,'capture'))
                    raise RuntimeError('stop')
        self.assertIs(s.lock100.pilot100,s.pilot100)

    def test_probe_and_other_inputs_refused(self):
        for mode,name in [('probe',s.file+'.txt'),('pilot','wrong')]:
            with self.assertRaises(AssertionError):
                s.inputs(mode,[],name)

    def test_changed_source_prevents_review(self):
        with patch.object(s,'sha',return_value='bad'),self.assertRaises(ValueError):
            s.staged()

    def test_only_recorded_failure_can_be_archived(self):
        with patch.object(s,'sha',return_value='bad'),self.assertRaises(AssertionError):
            s.replay()
