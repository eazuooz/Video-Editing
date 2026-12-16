import unittest
from timing089 import TOTAL, stamp, ticks, expand, validate
from series import P, read


class HearthClock(unittest.TestCase):
    def test_no_drops_or_repeats_in_selected_windows(self):
        unique = set()
        for window in read(P/'trials/092-game-study-v3.json')['studyWindows']:
            pts = [stamp(i) for i in range(window['first'],window['stop'])]
            self.assertEqual(expand(pts),pts)
            self.assertTrue(unique.isdisjoint(pts))
            unique.update(pts)
        self.assertEqual(len(unique),894)
        for old in ('027','057','089'):
            for shot in read(P/f'plans/{old}.json')['gameShots'].values():
                if shot['clip'] != 'yDpw9_oe1Eg':
                    continue
                if 'cuts' in shot:
                    for part in shot['cuts']:
                        self.assertTrue(unique.isdisjoint(part['pts']))
                else:
                    a,b = (round(shot[k]*60000) for k in ('start','end'))
                    self.assertFalse(any(t < b and a < t+1001 for t in unique))


    def test_sources(self):
        from cook092 import kit, signature
        self.assertEqual(len(signature()),8)
        shapes=kit()
        self.assertEqual([len(x['tri'])//3 for x in shapes.values()],[620,696,396,192,48])
        for part in shapes.values():
            self.assertEqual(len(part['tri']),3*len(part['mat']))
            self.assertGreaterEqual(min(part['xyz']),0)
            self.assertLessEqual(max(part['xyz']),1)
