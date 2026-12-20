"""Playback tests never stage a cut or start Chrome."""
from pathlib import Path
import unittest

import package111 as pkg
from series import D


class ConcertinaPackage(unittest.TestCase):
    def test_wrong_key(self):
        pkg.check_sources()
        for bad in ('../111','aca129b0985a485d8af2','z'*20):
            with self.assertRaises(ValueError):
                pkg.locate(bad)
        self.assertEqual(pkg.locate(pkg.KEY)[0],pkg.finish.QA)

    def test_pc_links(self):
        data=pkg.page('a < b & c',pkg.FILES).decode()
        parser=pkg.Links()
        parser.feed(data)
        self.assertIn('a &lt; b &amp; c',data)
        self.assertIn('1분 30.33초',data)
        self.assertEqual({p.name for p in parser.paths},pkg.FILES)
        self.assertTrue(all(p.parent==pkg.FOLDER for p in parser.paths))

    def test_no_partial_audit(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(dir=D/'temp') as tmp:
            with self.assertRaises(FileNotFoundError):
                pkg.finished_audio(Path(tmp))

    def test_teaching_and_counterexample(self):
        from series import read
        import lesson111
        subs=read(pkg.finish.QA/'subtitles.json')
        mapping=lesson111.compare(subs)
        self.assertEqual(len(mapping['comparison']),9)
        self.assertEqual([w['first'] for w in mapping['gameWindows']],[0,3831,5021])
        covered={i for part in mapping['comparison'] for i in part['cues']}
        self.assertEqual(set(range(1,45)),covered)
        subs[27]['end']+=1
        with self.assertRaises((RuntimeError,ValueError)):
            lesson111.compare(subs)
