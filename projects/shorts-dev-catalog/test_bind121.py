"""Only approved text records and artificial visible lengths. No media or live jobs."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

import bind121 as b


class TestBindingProposal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = b.build()
        cls.plan = cls.out['plan']
        cls.game = cls.plan['gameShots']

    def test_preview_only(self):
        result = self.out
        self.assertTrue(result['holds'])
        self.assertFalse(any(result[k] for k in ('canBind','mediaRead','humanApproved','finalCapture')))
        self.assertEqual(self.plan['status'],'draft')
        self.assertFalse(any(self.plan[k] for k in ('scriptLocked','approvedForNarration','voiceTimed',
                          'trialComplete','pilotAccepted','sourceAudio','selected','publicUseConfirmed')))
        self.assertTrue(all(not s['confirmed'] and not s['sourceAudio'] for s in self.game.values()))
        self.assertEqual(result['simulation'],b.prep.PLAN_SHA)

    def test_do_not_reopen_completed_or_excluded_episode(self):
        real = b.json.loads
        for stale in ('excludedClaude','newReady'):
            with self.subTest(field=stale), patch.object(b.json,'loads',
                  return_value={'remaining':[121],'excludedClaude':[],'newReady':[],stale:[121]}):
                with self.assertRaisesRegex(ValueError,'scope'):
                    b.scope()
        self.assertIs(b.json.loads,real)

    def test_paragraphs_keep_original_voice(self):
        spec,draft,_,_ = b.prep.ledger()
        self.assertEqual([x['ko'] for x in draft['lines']], [x['ko'] for x in self.plan['lines']])
        changed = {str(y['id']):y['en'] for x,y in zip(draft['lines'],self.plan['lines'],strict=True)
                   if x['en']!=y['en']}
        self.assertEqual(changed,spec['enAlternatives'])
        self.assertEqual(len(changed),18)
        self.assertEqual([s['shot'] for s in self.out['scenes']],b.ORDER)
        for group in self.out['scenes']:
            self.assertEqual(group['textSha'],sha256(group['text'].encode()).hexdigest())
            self.assertTrue(all(c['wordTargets'] and len(c['en'])<=36 for c in group['cues']))
        broken = deepcopy(self.plan)
        broken['lines'].pop(25)
        with self.assertRaisesRegex(ValueError,'cue'):
            b.paragraphs(broken)

    def test_only_whole_ordered_words(self):
        for ko in ('세 장이었죠', '세 장이 세 장이'):
            with self.assertRaisesRegex(ValueError,'phrase'):
                b.anchors(dict(id=1,ko=ko),[])
        with self.assertRaisesRegex(ValueError,'phrase'):
            b.anchors(dict(id=10,ko='칠 번까지 영 번부터'),[])
        self.assertEqual(self.plan['lines'][20]['wordTargets'][0]['scriptWords'],[0,3])
        self.assertEqual([(x['spokenKo'],x['tick']) for x in self.plan['lines'][50]['wordTargets']],
                         [('끝 보상은',0),('세 층이라',60),('육천 개뿐이에요',None)])
        self.assertEqual([x['tick'] for x in self.plan['lines'][60]['wordTargets']],[0,30,60])

    def test_real_candidates_synthetic_durations(self):
        self.assertEqual(self.game['G1']['coverCandidate'],27691)
        for shot,lengths,bounds in [('G1',[110,115,110],[27657,27684]),('G2',[115,115],[43517,43528])]:
            slot = self.game[shot]
            starts = b.start_range(slot,lengths)
            a,z = slot['sourceFrames']
            # Enumerate every possible normal-speed cut independently, including the final frame.
            matches = []
            for start in range(a,z-sum(lengths)+1):
                slots = [r['id'] for r,n in zip(slot['anchors'],lengths) for _ in range(n)]
                if all(0<=f-start<len(slots) and slots[f-start]==r['id']
                       for r in slot['anchors'] for f,_ in r['framePts']):
                    matches.append(start)
            self.assertEqual(starts,bounds)
            self.assertEqual(matches,list(range(starts[0],starts[1]+1)))

    def test_durations_and_pts_fail_closed(self):
        for name,lengths in [('G1',[104,110]),('G1',[103,110,94]),('G2',[107,104.0]),
                             ('G1',[150,120,100]),('G2',[250,110]),('G2',[210,175])]:
            with self.subTest(lengths=lengths), self.assertRaises(ValueError):
                b.start_range(self.game[name],lengths)
        stale = deepcopy(self.game['G2'])
        stale['anchors'][1]['framePts'][0][1] += 1
        with self.assertRaisesRegex(ValueError,'timestamp'):
            b.start_range(stale,[115,115])

    def test_all_trials_remain_pending(self):
        demos = self.out['experiments']
        self.assertEqual(len(demos),17)
        self.assertTrue(all(x['newTrialRequired'] and not x['matchesExplanation'] for x in demos.values()))
        self.assertEqual(sum(len(x['keys']) for x in demos.values()),249)
        c = self.out['coverage']
        self.assertEqual((c['pilotStates'],c['missing']),(204,533))
        self.assertNotEqual(c['bindings'][42][60],c['bindings'][62][60])
        self.assertEqual(sorted(c['missingByCue']),[9,14,15,16,20,41,42,44,47,51,57,61])
        self.assertGreater(self.out['routing']['minAt375Inset'],4)

    def test_redraw_transition_and_row_identity(self):
        _,_,pilot,_ = b.prep.ledger()
        pilot['checks'][233]['measured']['rejected'] = 2768
        with self.assertRaisesRegex(ValueError,'Redraw'):
            b.parts(self.plan,pilot)
        pilot['checks'][234]['tick'] = 29
        with self.assertRaisesRegex(ValueError,'identity'):
            b.parts(self.plan,pilot)


if __name__=='__main__':
    unittest.main()
