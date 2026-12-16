from timing087 import TOTAL, stamp, ticks, expand, validate
from series import P,read
import unittest


class CornerClock(unittest.TestCase):
    def test_all_frames_and_windows(self):
        pts = [stamp(i) for i in range(TOTAL)]
        self.assertEqual(pts[:5],[0,256,512,768,1024])
        self.assertEqual(pts[-1],14055680)
        self.assertEqual(ticks(len(pts)),TOTAL)
        self.assertEqual({b-a for a,b in zip(pts,pts[1:])},{256})
        validate(pts,pts)
        selected=set()
        for shot in read(P/'trials/087-game-study.json')['studyWindows']:
            cut=pts[shot['first']:shot['stop']]
            self.assertEqual(expand(cut),cut)
            self.assertTrue(selected.isdisjoint(cut))
            selected.update(cut)
        self.assertEqual(len(selected),984)

    def test_wrong_phase_or_missing_tick(self):
        for bad in ([],[-1],[1],[0,256,513],[256,768],[(TOTAL-1)*256,TOTAL*256],[0.,256]):
            with self.assertRaises(ValueError):
                expand(bad)
        with self.assertRaises(ValueError):
            validate([0,256],[0,0,256])


    def test_no_repeat_of_079(self):
        old = read(P/'plans/079.json')
        new = read(P/'trials/087-game-study.json')['studyWindows']
        earlier = {p for g in old['gameShots'].values() for c in g['cuts'] for p in c['pts']}
        self.assertTrue(earlier)
        for shot in new:
            pts = [stamp(i) for i in range(shot['first'],shot['stop'])]
            self.assertTrue(earlier.isdisjoint(pts))
