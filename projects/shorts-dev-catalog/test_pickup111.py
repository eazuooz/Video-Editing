import copy
import unittest
import pickup111 as p
from series import P, read, sha

class TestConcertinaPickup(unittest.TestCase):
    def setUp(self):
        path=p.OLD if p.OLD.exists() else P/'plans/111.json'
        self.assertEqual(sha(path),p.score.PLAN)
        self.original=read(path)

    def test_minimal(self):
        old=copy.deepcopy(self.original)
        candidate=p.proposal(old,copy.deepcopy(p.CHANGES))
        self.assertEqual(old,self.original)
        self.assertEqual([b['id'] for a,b in zip(old['lines'],candidate['lines'],strict=True) if a!=b],
                         [5,10,15,21,29,31,41,43])
        self.assertEqual([a['shot'] for a in old['lines']],[b['shot'] for b in candidate['lines']])
        self.assertEqual(len(p.narrate.check(111,candidate,p.narrate.inventory())),8)
        self.assertEqual(old['gameShots'],candidate['gameShots'])
        self.assertIn('작은 악기',candidate['lines'][28]['ko'])
        self.assertIn('흰 점',candidate['lines'][40]['ko'])

    def test_reject_unreviewed(self):
        for changes in ({},dict(reversed(list(p.CHANGES.items()))),
                        {**p.CHANGES,'43':['손','Hand.']},{**p.CHANGES,'38':['팔','Arm.']}):
            with self.assertRaises(ValueError):
                p.proposal(self.original,changes)

    def test_original_not_changed(self):
        self.assertEqual(sha(p.narrate.proofpath(111,p.score.PLAN)),p.VOICE)
        self.assertEqual(sha(p.ROOT/('blind-'+p.VOICE[:20])/'audit.json'),p.AUDIT)
        self.assertEqual(len(read(p.narrate.proofpath(111,p.score.PLAN))['items']),44)
