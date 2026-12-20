"""Test independent source windows without decoding the game or opening the editor."""
from fractions import Fraction
import unittest
from unittest.mock import patch

import aisle128
import inspect_aisle as source
from decisions import check, inventory
from series import P, R, read, sha


class Study128(unittest.TestCase):
    def test_draft(self):
        study=read(source.NOTES)
        self.assertEqual(study['testDesign'],aisle128.report())
        pins=study['hashes']
        self.assertTrue(all(sha(R/name)==h for name,h in pins['assets'].items()))
        self.assertEqual(sha(P/'aisle128.py'),pins['model'])
        self.assertEqual(sha(P/'test_aisle128.py'),pins['tests'])
        clips=check(128,read(source.DRAFT),inventory())
        self.assertEqual(len(clips),21)
        self.assertTrue(all(r['installed'] and r['inputsFound'] for r in clips))

    def test_disjoint_on_nominal_clock(self):
        rec,items=source.prepare(128)
        self.assertFalse(rec['selected'] or rec['humanApproved'] or rec['sourceAudio'])
        self.assertEqual([v['viewport'][0] for v in items.values()],[374,380,324])
        self.assertEqual({item['n'] for item in rec['excluded']},{18})
        nominal=source.clock(list(range(0,350*15360,256)),Fraction(1,15360),0)
        cuts=[source.window(item,nominal,rec['excluded']) for item in items.values()]
        self.assertEqual([len(c['pts'])for c in cuts],[216,204,240])
        with self.assertRaises(ValueError):
            source.window(dict(items['G1'],start=302.75),nominal,rec['excluded'])

    def test_reject_bad_source(self):
        study=read(source.NOTES)
        items=study['windows']
        doc=read(source.DRAFT)
        for move in [dict(start=301),dict(viewport=[706,0,1000,1000]),dict(shot='G2')]:
            with self.assertRaises(ValueError):
                source.plan_crops([dict(items[0],**move),*items[1:]],study['avoid'],doc)
        with patch.object(source,'DRAFT_PIN','changed'):
            with self.assertRaises(ValueError):
                source.prepare(128)
