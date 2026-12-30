"""#120 tests use local text receipts and generated score dictionaries only."""
from copy import deepcopy
from fractions import Fraction
from itertools import product
from pathlib import Path
import unittest

import prep120 as prep
import score120 as score


def items(i,t,kind,side=0):
    return [p for p in score.scene(i,t,side)['items'] if p['kind']==kind]


class WaitingTest(unittest.TestCase):
    def test_overlap_and_edges(self):
        for n in range(5):
            for m in range(1,5):
                yes = sum('0'*m in ''.join(str(int(k==1)) for k in row)
                          for row in product(range(1,8),repeat=n))
                self.assertEqual(prep.run_probability(n,m),Fraction(yes,7**n))
        for n,m in [(True,1),(-1,2),(1,0),(4,1.5)]:
            self.assertRaises(ValueError,prep.run_probability,n,m)

    def test_no_media_or_unpinned_text(self):
        self.assertRaisesRegex(ValueError,'Text sources only',prep.read,Path('video.mp4'),'')
        self.assertRaisesRegex(ValueError,'Stale',prep.read,Path(__file__),'wrong')


class TextStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = prep.plan()
        cls.d,cls.old,_,_,cls.pilot = prep.documents()

    def test_scope_and_credit(self):
        self.assertFalse(self.r['approved'] or self.r['mediaRead'])
        self.assertTrue(self.r['holds'])
        self.assertEqual(set(self.r['game']),{'G1','G2'})
        for name,frames,anchor,pts in [('G1',[9501,9945],9581,159684),
                                       ('G2',[26322,26724],26540,442333)]:
            g = self.r['game'][name]
            self.assertFalse(g['confirmed'])
            self.assertEqual((g['candidate'],g['anchorFrame'],g['anchorPtsMs']),(frames,anchor,pts))
            self.assertIn([anchor,pts],g['marksFrameAndPtsMs'])

    def test_reject_bad_cues(self):
        for cue,change in [(39,{'endTick':30}),(54,{'later':[['십 퍼센트예요',23]]}),
                           (13,{'spokenKo':'일 번'}),(32,{'en':'x'*37}),
                           (40,{'id':41}),(45,{'earlier':[['앞에서',30]]})]:
            bad = deepcopy(self.d)
            bad['lines'][cue-1].update(change)
            self.assertRaises(ValueError,prep.validate,bad,self.old)

    def test_all_native_refs_and_question_hold(self):
        r = self.r
        self.assertEqual((r['fullTicks'],r['usableTicks']),(3843,3812))
        self.assertEqual((r['fullStates'],r['usableStates']),(859,858))
        self.assertEqual((r['pilotStates'],r['reusablePilotStates']),(113,112))
        rows = r['bindings']
        self.assertEqual(set(rows),set(score.VIEWS))
        self.assertEqual(len(rows[39]),30)
        self.assertEqual(len(items(39,29,'token')),8)
        self.assertEqual(items(39,30,'token')[-1]['n'],7)
        self.assertEqual(items(40,0,'token')[-1]['n'],7)
        self.assertEqual(rows[7],rows[28])
        refs = {ref for values in rows.values() for ref in values}
        self.assertEqual(sum(k=='pilot' for k,_ in refs),112)
        self.assertEqual(sum(k=='missing' for k,_ in refs),746)
        self.assertEqual(len(r['toFilm']),746)
        for j,(i,t) in enumerate(r['toFilm']):
            self.assertEqual(rows[i][t],('missing',j))

    def test_flips_keep_order_even_if_images_identical(self):
        self.assertEqual(self.r['dimHalfOpen'],{8:[[39,46]],34:[[43,49]],42:[[24,37]],
                                              47:[[12,19],[42,49]]})
        x,y = (self.r['bindings'][42][t] for t in (29,31))
        self.assertNotEqual(x,y)
        self.assertEqual(x[0],y[0])
        self.assertEqual(x[0],'pilot')
        frames = self.pilot['frames']
        self.assertEqual(frames[f'{x[1]:05}.png'],frames[f'{y[1]:05}.png'])
        indices = lambda t:[o['index'] for o in items(42,t,'token') if o['n']==1]
        self.assertEqual((indices(29),indices(31)),([6,7],[0,13]))

    def test_upright_and_bounds(self):
        g = self.r['geometry']
        self.assertEqual(g['pilot375']['ruler'],[13.381,13.381,5.241,4.63])
        self.assertEqual(g['projectedInset375']['bend'][1],10.891)
        self.assertEqual(g['projectedInsetGlyph375'],8.964)

    def test_labels_must_follow_state(self):
        self.assertEqual([sum(o['group']==0 for o in items(11,t,'token'))
                          for t in (0,29,30,60)],[6,6,7,7])
        self.assertEqual([len(items(54,t,'success')) for t in (11,12,23,24)],[0,1,1,1])
        self.assertEqual([len(items(54,t,'cell')) for t in (11,12,23,24)],[28,28,28,10])
        self.assertEqual([len(items(58,t,'success')) for t in (17,18)],[0,2])
        self.assertEqual([len(items(i,t,'area')) for i,t in [(60,23),(60,24),(62,60),(63,0)]],
                         [0,1,1,2])

    def test_ruler_is_illustrative(self):
        n = self.r['calculation']
        self.assertEqual(round(n['oneWindowPct'],2),0.84)
        self.assertEqual([round(n[k],2) for k in ('any31Pct','any30Pct')],[70.43,76.08])
        self.assertEqual(n['starts'],970)
        for panel in [0,1]:
            selected = lambda i,t:[o['n'] for o in items(i,t,'bead',panel) if o['group']]
            self.assertNotIn(1,selected(20,60))
            self.assertIn(1,selected(25,30))
        self.assertEqual(score.start(25,1)+31,1000)

    def test_repeat_and_critical_condition(self):
        r = self.r['calculation']
        self.assertEqual((r['waitOthers'],r['nextBarBy']),(12,13))
        self.assertEqual(r['repeatWithReplacement'],'1/7')
        self.assertEqual(round(r['triesPerSuccess'],2),3.78)
        self.assertEqual(round(r['ratePct'],2),26.44)
        self.assertEqual(round(r['fixedPairAfterHitPct'],2),6.99)
        self.assertEqual(r['risingPairAfterHitPct'],1)
        self.assertGreater(r['risingToFixedRatio'],1/7)
        self.assertAlmostEqual(r['risingToFixedRatio'],1/7,places=3)


if __name__=='__main__':
    unittest.main()
