"""No decoding or lease acquisition. Synthetic 25 fps clock for arithmetic only."""
from fractions import Fraction
import unittest
from unittest.mock import patch

import inspect118 as ink
import scene_windows as field
from series import P,read


class Windows(unittest.TestCase):
    def setUp(self):
        draft = read(P/'drafts/118-pilot.json')
        self.rows = field.candidates(read(ink.TRIAL)['windows'],[],draft)
        self.clock = field.clock(list(range(0,210*12800,512)),Fraction(1,12800),0)

    def test_coverage_and_guards(self):
        seen = set()
        cuts = ink.cuts_for(self.rows,self.clock)
        self.assertEqual(list(cuts),['G1a','G1b','G2a','G2b'])
        for key,row in cuts.items():
            self.assertEqual(row['cues'],[1,2] if key.startswith('G1') else [29,30])
            self.assertEqual(row['startPts'],round(row['start']*12800))
            self.assertEqual(row['stopPts'],round(row['end']*12800))
            pts = row['before']+row['pts']+row['after']
            self.assertEqual(len(pts),len(row['pts'])+12)
            self.assertFalse(seen.intersection(pts))
            seen.update(pts)

    def test_missing_reference_sample(self):
        self.clock['packetPts'].remove(2083840)
        with self.assertRaisesRegex(ValueError,'Missing survey frame'):
            ink.cuts_for(self.rows,self.clock)

    def test_wrong_clock(self):
        self.clock['timeBase']=[1,25000]
        with self.assertRaisesRegex(ValueError,'presentation clock'):
            ink.cuts_for(self.rows,self.clock)

    def test_already_claimed(self):
        with patch.object(ink.field,'active'),patch.object(ink.queue,'scope_check',return_value=[118]), \
             patch.object(ink.queue,'sibling_exists',return_value=True),patch.object(ink,'reserve') as lease:
            with self.assertRaisesRegex(ValueError,'ownership'):
                ink.prepare()
            lease.assert_not_called()

    def test_never_reopen_partial(self):
        with patch.object(ink,'prepare',return_value=(P,{'method':'example'},{})),patch.object(ink,'guard') as g:
            with self.assertRaisesRegex(ValueError,'existing attempt'):
                ink.once('example')
            g.assert_not_called()
