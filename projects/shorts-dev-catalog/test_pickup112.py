import copy
import unittest
import pickup112 as p
from series import P, read, sha

class TestMinePickup(unittest.TestCase):
    def setUp(self):
        path=p.OLD if p.OLD.exists() else P/'plans/112.json'
        self.assertEqual(sha(path),p.close112.PLAN)
        self.original=read(path)

    def test_minimal(self):
        old=copy.deepcopy(self.original)
        candidate=p.proposal(old,copy.deepcopy(p.CHANGES))
        self.assertEqual(old,self.original)
        self.assertEqual([b['id'] for a,b in zip(old['lines'],candidate['lines'],strict=True) if a!=b],
                         [8,30,33,48,50,55])
        self.assertEqual([a['shot'] for a in old['lines']],[b['shot'] for b in candidate['lines']])
        self.assertEqual(len(p.narrate.check(112,candidate,p.narrate.inventory())),12)
        self.assertEqual(old['gameShots'],candidate['gameShots'])
        self.assertIn('왼쪽, 오른쪽',candidate['lines'][7]['ko'])
        self.assertIn('셋만',candidate['lines'][54]['ko'])

    def test_reject_unreviewed(self):
        for changes in ({},dict(reversed(list(p.CHANGES.items()))),
                        {**p.CHANGES,'55':['네 곳','Four.']},{**p.CHANGES,'29':['한 칸','One.']}):
            with self.assertRaises(ValueError):
                p.proposal(self.original,changes)

    def test_original_not_changed(self):
        self.assertEqual(sha(p.narrate.proofpath(112,p.close112.PLAN)),p.VOICE)
        self.assertEqual(sha(p.ROOT/('blind-'+p.VOICE[:20])/'audit.json'),p.AUDIT)
        self.assertEqual(len(read(p.narrate.proofpath(112,p.close112.PLAN))['items']),55)
