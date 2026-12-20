"""Rehearse source checks without opening a decoder."""
from fractions import Fraction
import unittest
from unittest.mock import patch

import inspect_crowd as study
from series import Q, read
import scene_windows as sw


class LaterWindows(unittest.TestCase):
    def test_track_clock(self):
        episode,requests=study.prepare(125)
        data=read(Q/'106/leaper-89fc05c3df31874c/contacts.json')
        self.assertEqual(data['source'],episode['source'])
        clock=sw.clock(data['packetPts'],Fraction(1,data['scale']),0)
        self.assertEqual(len(requests),4)
        for item in requests.values():
            cut=sw.window(item,clock,episode['excluded'])
            self.assertEqual(len(cut['before']),6)
            self.assertEqual(len(cut['after']),6)
            self.assertTrue(all(item['start']<=t<item['end'] for t in cut['seconds']))
            self.assertGreater(len(cut['pts']),130)

    def test_candidate_checks(self):
        old_counts=[6,3,6]
        for n,number in zip((124,125,126),old_counts):
            row,requests=study.prepare(n)
            self.assertEqual(len(row['excluded']),number)
            self.assertEqual(set(requests),{'G1a','G1b','G2a','G2b'})
            self.assertFalse(any(row[k] for k in ('continuousPlayback','publicUseConfirmed','videoComplete','selected')))
            for req in requests.values():
                self.assertFalse(req['confirmed'])
                self.assertTrue(req['cues'])
                sw.disjoint(*sw.bounds(req),row['excluded'])

    def test_pending_and_source(self):
        with self.assertRaises(ValueError):
            study.prepare(101)
        with patch.object(study,'sha',return_value='wrong'):
            with self.assertRaises(ValueError):
                study.prepare(124)
        with patch.object(study,'active',side_effect=ValueError('already delivered')):
            with self.assertRaisesRegex(ValueError,'already delivered'):
                study.prepare(125)

    def test_frame_context(self):
        clock=sw.clock(list(range(600)),Fraction(1,60),0)
        with self.assertRaises(ValueError):
            sw.window(dict(start=1,end=2),clock,[dict(start=2.05,end=2.5)])
