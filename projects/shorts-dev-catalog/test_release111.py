import unittest
import release111 as release


class Gates(unittest.TestCase):
    def test_source_and_exact_edition(self):
        mapping=release.sources()
        self.assertEqual(len(mapping['comparison']),9)
        self.assertEqual([r['window'] for r in mapping['gameWindows']],['open','open','fold'])
        with self.assertRaises(AssertionError):
            release.inspect({'n':101},'foreign')

    def test_misses_start_or_tail(self):
        cues=[dict(id=1,start=10,lead=2,samples=24000)]
        release.extra_coverage(cues,[dict(start=0,samples=28800)],{1})
        for offset,count in [(0,28799),(1,28800)]:
            with self.assertRaises(AssertionError):
                release.extra_coverage(cues,[dict(start=offset,samples=count)],{1})

    def test_no_discontinuous_player(self):
        with self.assertRaises(AssertionError):
            release.replay(dict(method='old'),{})
