"""Tests for Tetris Effect narration and sample handoff. Pure CPU, no media access."""
from copy import deepcopy
import unittest
from unittest import mock

import bind120 as b


class TokenBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,_,cls.study,_,cls.pilot = b.tokens.documents()

    def test_take_order(self):
        groups = b.paragraphs(self.d)
        self.assertEqual((19,'G2','D17'),(len(groups),groups[7]['shot'],groups[-1]['shot']))
        self.assertEqual([x for s in groups for x in s['cues']],self.d['lines'])
        bad = deepcopy(self.d)
        bad['lines'][22]['shot'] = 'G2'
        with self.assertRaises(ValueError):
            b.paragraphs(bad)

    def test_actual_clock(self):
        shots = b.games(self.d,self.study)
        for k,n,anchor,ms in [('G1',444,9581,159684),('G2',402,26540,442333)]:
            x = shots[k]
            self.assertTrue(x['trimAfterVoice'])
            self.assertFalse(x['sourceAudio'] or x['publicApproval'])
            self.assertEqual((n,anchor,ms),(x['frames'],x['anchors'][0]['sourceFrame'],x['anchors'][0]['sourcePtsMs']))
            cut, = x['cuts']
            self.assertEqual(ms,cut['pts'][anchor-cut['sourceFrames'][0]])
            self.assertEqual([1,1000],cut['timeBase'])

    def test_one_observation_per_panel(self):
        parts = b.parts(self.d,self.pilot)
        self.assertEqual(len(parts),17)
        self.assertEqual([t for i,t,_ in parts['D9']['keys'] if i==39],[0])
        self.assertEqual([i for i in sorted({k[0] for p in parts.values() for k in p['keys']})],
                         list(range(4,26))+list(range(28,69)))
        bad = deepcopy(self.pilot)
        bad['checks'][180]['panels'].pop()
        with self.assertRaises(ValueError):
            b.parts(self.d,bad)

    def test_moved_anchor(self):
        draft = deepcopy(self.d)
        draft['lines'][1]['gameAnchor'] += 1
        with self.assertRaises(ValueError):
            b.games(draft,self.study)

    def test_distribution_not_inferred_from_game(self):
        doc = b.build()
        self.assertEqual(b.signature(doc[b.PLAN]),doc[b.PILOT]['planSha'])
        self.assertEqual(b.signature(doc[b.PILOT]),doc[b.TRIAL]['pilotSha'])
        self.assertEqual(b.signature(doc[b.LINK]),doc[b.TRIAL]['sha256'])
        self.assertEqual(doc[b.LINK]['originalPlan'],self.pilot['inputs']['plan'])
        self.assertTrue(all(x['diagnostics']['sha256']==self.study['pilot']
                            for x in doc[b.PILOT]['experiments'].values()))
        self.assertFalse(any(doc[b.PLAN][k] for k in ('finalCapture','voiceTimed','publicUseConfirmed')))
        self.assertAlmostEqual(doc[b.PLAN]['calculation']['any31Pct'],70.43216678)
        self.assertEqual(doc[b.PLAN]['calculation']['nextBarBy'],13)

    def test_reject_early_lock(self):
        with mock.patch.object(b,'free'), mock.patch.object(b,'exclusive') as acquire:
            with self.assertRaises(ValueError):
                b.save('a'*64,'b'*64,'c'*64)
            acquire.assert_not_called()
