import unittest
from unittest.mock import patch
import second113 as s


class DistinctSource(unittest.TestCase):
    def test_second_candidate_has_separate_output_and_receipts(self):
        self.assertNotEqual(s.CANDIDATE,s.PRIMARY)
        self.assertFalse(set(s.media.records(s.ALT)) & {s.START,s.RESULT})
        self.assertEqual(s.media.local(s.ALT)['id'],s.CANDIDATE.name)

    def test_do_not_treat_a_failed_transfer_as_a_completed_game(self):
        self.assertEqual(s.media.inventory(s.PRIMARY),'partial')
        s.original()
        with patch.object(s,'sha',side_effect=lambda p:'0'*64 if p==s.PART else s.media.sha(p)):
            with self.assertRaises(s.media.Hold):
                s.original()

    def test_unverified_or_partial_alternate_is_not_selectable(self):
        lead=s.media.local(s.ALT)
        with self.assertRaises(s.media.Hold):
            s.media.fresh(s.ALT,lead,dict(availability='private'))
        with self.assertRaises(s.media.Hold):
            s.media.measured(s.ALT,lead,dict(streams=[]),s.PART.stat().st_size)

    def test_no_access_to_excluded_episode(self):
        with patch.object(s.media.queue,'scope_check',return_value=[114]):
            with self.assertRaises(s.media.Hold):
                s.preflight()
