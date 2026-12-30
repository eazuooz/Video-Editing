"""CPU-only checks for #125. Use the production launcher's -B -m unittest."""
from copy import deepcopy
import json
import unittest

import prep125 as prep
import score125 as score


class Lesson125(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.base, cls.lead, cls.alt, get = prep.documents()
        cls.get = staticmethod(get)
        cls.plan = prep.plan()

    def test_evidence_is_not_permission(self):
        self.assertFalse(any(self.plan[k] for k in ('approved','mediaRead','voiceTimed','pilotAccepted')))
        self.assertTrue(self.plan['holds'])
        with self.assertRaisesRegex(ValueError,'Text inputs only'):
            prep.read('no-such-file.png','')
        with self.assertRaisesRegex(ValueError,'Stale'):
            prep.read(prep.P/'drafts/125-lesson-v2.json','0'*64)
        with self.assertRaisesRegex(ValueError,'Draft only'):
            prep.lesson(dict(self.d,approvedForNarration=True),self.base)

    def test_story_words_and_triggers(self):
        words = self.get(prep.Q.parent/'reference/asr/B79.json')['words']
        ref = self.d['reference']
        beats = [dict(refVoiceSec=x['refSec']) for x in ref['beats']]
        words[43]['timestamp'][1] = words[43]['timestamp'][0]
        with self.assertRaisesRegex(ValueError,'Nonpositive'):
            prep.reference(ref,words,beats,self.d['lines'])
        d = deepcopy(self.d)
        d['lines'][20]['spokenKo'] = '센티'
        with self.assertRaisesRegex(ValueError,'Whole phrase 21'):
            prep.lesson(d,self.base)
        self.assertEqual([h['words'] for h in self.plan['wordRanges'][59]],['옮기니','닿네요'])

    def test_game_clocks_not_sibling_slots(self):
        g = self.plan['game']
        self.assertEqual([g[k]['availableMs'] for k in ('G1','G2')],[3321,1568])
        self.assertEqual([x['targetPts'] for x in g['G1']['candidates']],[29663,32499,62496])
        self.assertEqual(g['G2']['candidates'][0]['targetPts'],91909)
        self.assertFalse(any(x['confirmed'] for x in g.values()))
        d = deepcopy(self.d)
        d['gameCandidates']['G1']['cuts'][0]['pts'][1] += 1
        with self.assertRaisesRegex(ValueError,'Game cut'):
            prep.game(d,self.lead,self.alt,self.get)

    def test_every_binding_has_correct_views_and_state(self):
        p = self.plan
        self.assertEqual([p[k] for k in ('fullTicks','fullStates','pilotTicks','pilotStates','missingStates')],
                         [3477,416,2431,110,306])
        table = dict(pilot=list(score.pilot()),missing=[score.pose(*x) for x in p['toFilm']])
        unique = {k:{prep.key(r) for r in rows} for k,rows in table.items()}
        self.assertFalse(unique['pilot'] & unique['missing'])
        self.assertEqual(len(unique['missing']),len(p['toFilm']))
        for cue,(i,a,b) in p['nativeRanges'].items():
            self.assertEqual([prep.key(table[k][j]) for k,j in p['bindings'][cue]],
                             [prep.key(score.pose(i,t)) for t in range(a,b)])
        self.assertEqual(p['nativeRanges'][3],[4,0,3])
        self.assertEqual(p['nativeRanges'][34],[35,0,5])
        for cue in (3,34):
            self.assertEqual(len(set(p['bindings'][cue])),1)
            self.assertEqual(p['bindings'][cue][-1][0],'pilot')
        d = deepcopy(self.d)
        d['controls'][7]['lowerView'] = 'triangle'
        with self.assertRaisesRegex(ValueError,'Experiment 8'):
            prep.lesson(d,self.base)

    def test_native_trace_corruption(self):
        trace = list(map(json.loads,prep.read(prep.W/'trace.jsonl',self.d['pilot']['trace']).splitlines()))
        trace[1]['marks'][0] += 1
        with self.assertRaisesRegex(ValueError,'marks'):
            prep.audit(list(score.pilot()),trace)

    def test_threshold_is_not_airborne(self):
        events = self.plan['events']
        for key,t,foot,down in [('signal',24,0,True),('firstAir',25,0,False),
                                ('nextSignal',48,3,True),('nextAir',49,3,False)]:
            r = score.pose(*events[key])
            self.assertEqual((r['clock'],score.expected(r)['legs'][foot]['contact']),(t,down))
        self.assertEqual(self.plan['quantities']['edgeGap'],[-2,12])
        self.assertEqual(self.plan['quantities']['contactCounts'],[3,6,3])
        self.assertEqual(self.plan['quantities']['missing'],[10,0])


if __name__=='__main__':
    unittest.main()
