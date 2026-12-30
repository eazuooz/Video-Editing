"""Offline checks against the v2 text receipts."""
from copy import deepcopy
import unittest

import prep124 as p
import score124 as score


class Rail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = p.plan()
        cls.d,cls.base,cls.pilot,get = p.documents()
        cls.get = staticmethod(get)

    def test_addresses(self):
        r = self.r
        self.assertEqual((r['fullTicks'],r['pilotTicks'],r['pilotStates'],r['missingStates']),
                         (3355,1913,213,1298))
        keys = dict(pilot=list(map(p.key,score.pilot())),
                    missing=[p.key(score.pose(i,t)) for i,t in r['toFilm']])
        self.assertFalse(set(keys['pilot'])&set(keys['missing']))
        self.assertEqual(len(set(keys['missing'])),1298)
        for i in score.VIEWS:
            self.assertEqual([keys[k][j] for k,j in r['bindings'][i]],
                             [p.key(score.pose(i,t)) for t in range(61)])
        self.assertNotEqual(p.key(score.pose(57,60)),p.key(score.pose(59,0)))

    def test_words(self):
        for i,expected in [(38,['반 장','떨어져요']),(39,['예순 장이면','팔 밀리초예요'])]:
            self.assertEqual([w['words'] for w in self.r['wordRanges'][i]],expected)
        bad = deepcopy(self.d)
        bad['lines'][37]['ko'] = '떨어져요 반 장'
        self.assertRaises(ValueError,p.lesson,bad,self.base)

    def test_contact(self):
        def lamps(i,t):
            return score.expected(score.pose(i,t))['lamps']
        self.assertTrue(lamps(37,60)[0] and lamps(38,45)[0])
        self.assertFalse(lamps(38,46)[0])
        self.assertTrue(lamps(18,60)[1])
        self.assertFalse(lamps(19,60)[1])
        self.assertEqual(self.r['events']['separated'],[38,46])
        self.assertAlmostEqual(self.r['events']['ms'],1000/120)
        bad = deepcopy(self.pilot)
        bad['checks'][232]['samples'][10] = 1
        self.assertRaisesRegex(ValueError,'Columns',p.events,bad)

    def test_game_and_scope(self):
        self.assertFalse(self.r['mediaRead'] or self.r['approved'] or self.r['voiceTimed'])
        self.assertEqual([g['outputFrames'] for g in self.r['game'].values()],[200,210])
        self.assertEqual([g['targetOutputIndex'] for g in self.r['game'].values()],[69,24])
        bad = deepcopy(self.d)
        bad['gameCandidates']['G2']['range'][0] -= 1
        self.assertRaises(ValueError,p.game,bad,self.get)
        self.assertRaises(ValueError,p.read,'game.mp4','')

    def test_pilot_binding(self):
        bad = deepcopy(self.pilot)
        bad['checks'][131]['tick'] = 45
        self.assertRaisesRegex(ValueError,'Pilot pose 131',p.native,self.d,bad)


if __name__=='__main__':
    unittest.main()
