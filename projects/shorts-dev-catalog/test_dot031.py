"""Regression tests for the two ambiguous lines and the direction-change demonstration."""
import unittest
from series import P, Q, O, sha, read
from grid031 import grid

class Direction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Q / '031'
        cls.plan = read(P / 'plans/031.json')
        cls.details = read(P / 'trials/031-assembly-source.json')
        def verified(name):
            ref = cls.details[name]
            p = cls.root / ref['path']
            assert sha(p) == ref['sha256']
            return read(p)
        cls.timing = verified('timing')
        cls.engine = verified('capture')
        cls.panels = verified('panels')

    def test_exact_camera_clock(self):
        actual = self.panels['frames']
        seen = set()
        for name, shot in self.plan['gameShots'].items():
            pts = [f['sourcePts'] for f in actual if f['shot'] == name]
            cut, = shot['cuts']
            ix = cut['pts'].index(pts[0])
            self.assertEqual(pts,cut['pts'][ix:ix+len(pts)])
            self.assertEqual(set(b-a for a,b in zip(pts,pts[1:])),{256})
            seen.update(pts)
        self.assertEqual(len(seen),len(actual))
        self.assertEqual(self.panels['decision']['scale'],'1/15360')

    def test_garden_arrow_changes_on_the_word(self):
        arrival, returning = self.timing['cues'][25:27]
        before = grid(arrival,arrival['count']-1,self.engine).tobytes()
        word = returning['edges']['start']
        self.assertEqual(word,118)
        self.assertEqual(grid(returning,word-1,self.engine).tobytes(),before)
        self.assertNotEqual(grid(returning,word,self.engine).tobytes(),before)
        self.assertEqual(returning['start']+word,4952)

    def test_two_corrected_phrases_survive(self):
        folder = self.root / ('blind-'+self.timing['voice'][:20])
        self.assertEqual(sha(folder/'audit.json'),self.timing['audit'])
        items = read(folder/'audit.json')['items']
        for i, text in [(18,'경계를 벗어납니다'),(24,'문에 다가갑니다')]:
            self.assertIn(text,items[i-1]['recognized'])
            self.assertIn(text,self.plan['lines'][i-1]['ko'])
            self.assertIn(text,(O/'031/ko.srt').read_text('utf8'))
        self.assertEqual(self.plan['lines'][16]['ko'],'내적이 영 점 오 이상이면 각도 검사를 통과해요.')

    def test_axis_regression_both_files(self):
        first = read(self.root/self.details['priorDir']/'luma-inspection.json')
        keep = {i for values in first['values'].values() for value,i in values if value<=20}
        self.assertEqual(keep,{1193,1401,1485})
        final = read(P/'delivery/031.json')
        edition = self.root/('edition-'+final['versionKey'])
        for kind in ('captioned','clean'):
            report=read(edition/(kind+'-audit.json'))
            self.assertEqual(report['file'],sha(O/('031/'+kind+'.mp4')))
            self.assertEqual(set(map(int,report['axisRetest'])),keep)
            self.assertGreater(report['minimumSd'],20)
            self.assertEqual(report['frames'],7540)
            self.assertFalse(report['captionMismatch'])

if __name__ == '__main__':
    unittest.main()
