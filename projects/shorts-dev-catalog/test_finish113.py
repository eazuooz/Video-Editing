"""Exercise the archived clock without decoding or touching any masters."""
from types import SimpleNamespace
import unittest
import finish113 as item
from finish113 import edit,read,sha

class BasinClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        log=edit.rush
        path=item.Q/'113/timing-df7856bfd02b93f267f0-bdd0948c1ae2.json'
        assert sha(path)==read(item.QA/'inputs.json')['timing']
        cls.book=read(path)
        cls.cues=cls.book['cues']
        cls.rows=log.index(cls.book,read(log.OBS),read(log.LOG))
        cls.e=SimpleNamespace(gameIndex={r['frame']:r for r in cls.rows},
                              engine=[(None,p['sha256']) for p in read(edit.CAPTURE)['probes']])

    def test_full_clock(self):
        test=item.Tracking(self.e)
        for cue in self.cues:
            for offset in range(cue['count']):
                xy=test.positions(cue,offset)
                self.assertEqual(not xy, 'sourcePts' in cue)
        coverage=test.finish()
        self.assertEqual(coverage['poses'],641)
        self.assertEqual(coverage['demo']+coverage['gameplay'],5906)
        self.assertEqual(coverage['diveFrame'],117)
        row=self.e.gameIndex[item.COVER]
        self.assertEqual((row['shot'],row['sourceIndex'],row['sourcePts']),('G1',136,4874752+84*256))

    def test_out_of_order(self):
        with self.assertRaisesRegex(ValueError,'clock'):
            item.Tracking(self.e).positions(self.cues[0],1)

    def test_changed_game(self):
        cue=dict(self.cues[0],sourcePts=[0])
        with self.assertRaisesRegex(ValueError,'gameplay'):
            item.Tracking(self.e).positions(cue,0)

    def test_changed_pose(self):
        demo=next(c for c in self.cues if 'views' in c)
        changed=SimpleNamespace(gameIndex=self.e.gameIndex,engine=[(None,'bad')]*641)
        test=item.Tracking(changed)
        test.game=demo['start']
        with self.assertRaisesRegex(ValueError,'state'):
            test.positions(demo,0)

    def test_partial_readback(self):
        with self.assertRaisesRegex(ValueError,'coverage'):
            item.Tracking(self.e).finish()

    def test_local(self):
        self.assertTrue(item.metadata()['localReviewOnly'])
        self.assertEqual(item.encoder.canonical(item.Q/'113'/item.QA.name),item.QA)
        with self.assertRaises(ValueError):
            item.encoder.canonical(item.P)

if __name__=='__main__':
    unittest.main()
