"""Playback tests never stage a cut or start Chrome."""
from pathlib import Path
import unittest
from unittest.mock import patch

import package106 as pkg
from series import D


class RobotPackage(unittest.TestCase):
    def test_wrong_key(self):
        pkg.check_sources()
        for bad in ('../106','aca129b0985a485d8af2','z'*20):
            with self.assertRaises(ValueError):
                pkg.locate(bad)
        self.assertEqual(pkg.locate(pkg.KEY)[0],pkg.solo.QA)

    def test_pc_links(self):
        data=pkg.page('a < b & c',pkg.FILES).decode()
        parser=pkg.Links()
        parser.feed(data)
        self.assertIn('a &lt; b &amp; c',data)
        self.assertIn('131.25초',data)
        self.assertEqual({p.name for p in parser.paths},pkg.FILES)
        self.assertTrue(all(p.parent==pkg.FOLDER for p in parser.paths))

    def test_no_partial_audit(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(dir=D/'temp') as tmp:
            with patch.object(pkg.solo,'proof',return_value={}):
                with self.assertRaises(FileNotFoundError):
                    pkg.finished_audio(Path(tmp))

    def test_teaching_and_counterexample(self):
        from series import read
        import lesson106
        subs=read(pkg.solo.QA/'subtitles.json')
        mapping=lesson106.compare(subs)
        self.assertEqual(len(mapping['comparison']),17)
        self.assertEqual([w['first'] for w in mapping['gameWindows']],[0,4191,6956])
        covered={i for part in mapping['comparison'] for i in part['cues']}
        self.assertEqual(set(range(1,63))-covered,set(mapping['additionalExperiment']['cues']))
        subs[27]['end']+=1
        with self.assertRaises((RuntimeError,ValueError)):
            lesson106.compare(subs)
