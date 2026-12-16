import unittest
from timing089 import TOTAL, stamp, ticks, expand, validate
from series import P, read


class GreenhouseClock(unittest.TestCase):
    def test_no_drops_or_repeats_in_selected_windows(self):
        unique = set()
        for window in read(P/'trials/089-game-study-v3.json')['studyWindows']:
            pts = [stamp(i) for i in range(window['first'],window['stop'])]
            self.assertEqual(expand(pts),pts)
            self.assertTrue(unique.isdisjoint(pts))
            unique.update(pts)
        self.assertEqual(len(unique),948)
        for old in ('027','057'):
            for shot in read(P/f'plans/{old}.json')['gameShots'].values():
                if shot['clip'] != 'yDpw9_oe1Eg':
                    continue
                if 'cuts' in shot:
                    for part in shot['cuts']:
                        self.assertTrue(unique.isdisjoint(part['pts']))
                else:
                    a,b = (round(shot[k]*60000) for k in ('start','end'))
                    self.assertFalse(any(t < b and a < t+1001 for t in unique))

    def test_centres_across_first_rounding_boundary(self):
        for length in (1,499,500,501,1001,1499,1500,TOTAL):
            a = [stamp(i) for i in range(TOTAL-length,TOTAL)]
            b = expand(a)
            self.assertLessEqual(abs(len(b)*1000-length*1001),500)
            self.assertEqual(sorted(set(b)),a)
            for i,t in enumerate(b):
                self.assertTrue(t-a[0] <= i*1000+500 < t-a[0]+1001)
        self.assertEqual(ticks(500),500)

    def test_reject_bad_phase_and_unplanned_repeat(self):
        for inp in ([],[0.0],[True],[1],[1001,3003],[1001,1001],[TOTAL*1001]):
            with self.assertRaises(ValueError):
                expand(inp)
        with self.assertRaises(ValueError):
            validate([1001,2002],[1001,1001,2002])
