"""CPU-only tests of word order, original pose selection and both guide lines."""
import re
import unittest

import score120 as score
from token_cues120 import marks, resolve, _lesson


def readout(i, tick=60, n=0, lang='ko'):
    words = [word for word, _ in marks(i)[:n]]
    j, t, labels = resolve(i, tick, words, lang)
    return (j, t), ' '.join(labels)


def items(key, kind):
    return [p for p in score.scene(*key, 0)['items'] if p['kind'] == kind]


class Tokens(unittest.TestCase):
    def test_exact_order(self):
        for i in score.VIEWS:
            line = _lesson()[i-1]
            self.assertEqual(line['shot'], f'D{score.VIEWS[i]}')
            plain = ' '+re.sub('[,?.!]', '', line['ko'])+' '
            prev = -1
            for phrase, t in marks(i):
                self.assertEqual(plain.count(' '+phrase+' '), 1)
                self.assertGreater(plain.index(' '+phrase+' '), prev)
                prev = plain.index(' '+phrase+' ')
        for args in [(1, 0), (26, 0), (45, True), (68, -1), (68, 61),
                     (54, 12, True), (54, 24, ['십 퍼센트예요']),
                     (54, 12, ['떴']), (68, 60, ['열두 개예요']*2), (51, 0, (), 'fr')]:
            with self.assertRaises(ValueError):
                resolve(*args)

    def test_inventory_and_replacement(self):
        self.assertEqual(len([a for a in items((11, 29), 'token') if a['group']==0]), 6)
        for lang, seven, odds in [('ko', '7개', '1/7'), ('en', 'seven', '1 in 7')]:
            self.assertNotIn(seven, readout(11, 29, 0, lang)[1])
            self.assertIn(seven, readout(11, 30, 0, lang)[1])
            self.assertNotIn(odds, readout(11, 60, 1, lang)[1])
            self.assertNotIn(odds, readout(12, 60, 0, lang)[1])
            self.assertIn(odds, readout(12, 0, 1, lang)[1])
        self.assertEqual([len(items(readout(14, 60, n)[0], 'miss')) for n in range(3)], [0, 10, 11])
        self.assertEqual(readout(14, 0, 1)[0], (14, 6))

    def test_drought(self):
        for lang in ('ko','en'):
            for i, result in [(20,'31'), (24,'70.43%'), (25,'970')]:
                self.assertNotIn(result, readout(i, 60, 0, lang)[1])
                self.assertIn(result, readout(i, 0, 1, lang)[1])
            self.assertNotIn('31', readout(19, 60, 1, lang)[1])
            self.assertIn('1,000', readout(24, 60, 1, lang)[1])
            self.assertIn('485', readout(25, 30, 1, lang)[1])
            self.assertIn('515', readout(25, 30, 1, lang)[1])
        self.assertTrue(any(p['group'] and p['tint'] == score.GOLD for p in items((25,30),'bead')))

    def test_bag_boundary_and_flips(self):
        for i, n in ((37, 6), (38, 7)):
            self.assertEqual(len(items(readout(i)[0], 'token')), n)
            self.assertEqual(len(items(readout(i, 0, 1)[0], 'token')), n+1)
        for lang in ('ko', 'en'):
            for i, count in ((39, 0), (39, 1), (40, 0)):
                key, words = readout(i, 60, count, lang)
                self.assertEqual([a['n'] for a in items(key, 'token')][6:], [1, 1])
                self.assertIn('?', words)
            key = readout(40, 0, 1, lang)[0]
            self.assertEqual(key, (40, 0))
            self.assertNotEqual(items(key, 'token')[8]['n'], 1)
            for i, t in ((8,42), (34,46), (42,30), (47,15), (47,45)):
                key, words = readout(i, t, int(t >= marks(i)[0][1]), lang)
                self.assertTrue(any(a['tint'] == score.DIM for a in items(key, 'token')))
                self.assertNotIn('1번', words)
                self.assertNotIn('3번', words)
                self.assertNotIn('each 1', words)
                self.assertFalse(any(a['tint'] == score.DIM for a in items(readout(i, 60, 1)[0], 'token')))

    def test_success_and_reset(self):
        for lang in ('ko', 'en'):
            self.assertNotIn('28%', readout(53, 60, 1, lang)[1])
            for count, chance, stars in [(0,28,0),(1,28,1),(2,10,1)]:
                for tick in (0,60):
                    key, words = readout(54, tick, count, lang)
                    self.assertEqual(len(items(key, 'cell')), chance)
                    self.assertEqual(len(items(key, 'success')), stars)
                    self.assertIn(f'{chance}%', words)
            for i, number in ((55,'3.78'), (56,'26.44%')):
                self.assertNotIn(number, readout(i, 60, 0, lang)[1])
                self.assertIn(number, readout(i, 0, 1, lang)[1])
        self.assertEqual([len(items(readout(58, tick, n)[0], 'success')) for tick,n in ((60,0),(0,1))], [0,2])

    def test_conditional_comparison(self):
        self.assertEqual(readout(60, 60, 0)[0], (60, 23))
        self.assertEqual(readout(60, 0, 1)[0], (60, 24))
        self.assertEqual(readout(63, 60, 0)[0], (62, 60))
        self.assertEqual(readout(63, 0, 1)[0], (63, 0))
        for lang in ('ko', 'en'):
            for i,n,areas in [(60,0,0), (60,1,1), (62,1,1), (63,0,1), (63,1,2), (64,0,2)]:
                key, words = readout(i, 60, n, lang)
                self.assertEqual(len(items(key,'area')), areas)
                self.assertNotIn('1%', words)
            for i, n in [(64,1), (65,0), (65,1)]:
                words = readout(i, 60, n, lang)[1]
                self.assertIn('1%', words)
                self.assertIn('6.99%', words)
                self.assertEqual('1/7' in words, (i,n)==(65,1))

    def test_outcome(self):
        for lang in ('ko', 'en'):
            for i in (45, 46, 67, 68):
                self.assertNotIn('12', readout(i, 60, 0, lang)[1])
            first = readout(68, 60, 1, lang)
            last = readout(68, 60, 2, lang)
            self.assertEqual(first[0], last[0])
            self.assertIn('12', first[1])
            self.assertNotIn('13', first[1])
            self.assertIn('13', last[1])
            self.assertEqual([b['index'] for b in items(last[0], 'bar')], list(range(1,13)))

    def test_both_languages_fit_at_each_gate(self):
        for i in score.VIEWS:
            for n in range(len(marks(i))+1):
                for t in (0, 30, 60):
                    ko, en = [readout(i,t,n,lang) for lang in ('ko','en')]
                    self.assertEqual(ko[0], en[0])
                    self.assertTrue(ko[1] and en[1])
                    self.assertLessEqual(ko[0][1], 29 if ko[0][0] == 39 else 60)


if __name__ == '__main__':
    unittest.main()
