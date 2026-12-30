"""Text inputs and CPU fixtures only. No pilot images, game media or production workers."""
from copy import deepcopy
from pathlib import Path
import unittest

import prep122 as prep
import score122 as score


class Railway(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = prep.plan()
        cls.d,cls.pilot,get = prep.documents()
        cls.get = staticmethod(get)

    def test_text_scope(self):
        r = self.report
        self.assertTrue(r['localReviewOnly'] and r['holds'])
        self.assertFalse(r['approved'] or r['voiceTimed'] or r['mediaRead'])
        for path in ('railway.mp4','00000.png','take.wav'):
            self.assertRaisesRegex(ValueError,'Text only',prep.read,Path(path),'')
        self.assertRaisesRegex(ValueError,'Stale',prep.read,Path(__file__),'')
        for fields in (dict(scriptLocked=True),dict(humanApproved=True),dict(localReviewOnly=False)):
            self.assertRaises(ValueError,prep.lesson,dict(self.d,**fields),self.pilot)

    def test_every_tick_resolves(self):
        r = self.report
        self.assertEqual((r['fullTicks'],r['pilotTicks']),(3843,3093))
        self.assertEqual((r['fullStates'],r['pilotStates'],r['missingStates']),(827,105,722))
        self.assertEqual(sum(r['missingByCue'].values()),len(r['toFilm']))
        before = [prep.key(x) for x in score.pilot()]
        after = [prep.key(score.pose(i,t)) for i,t in r['toFilm']]
        self.assertEqual(len(set(after)),722)
        self.assertFalse(set(before)&set(after))
        for j,(i,t) in enumerate(r['toFilm']):
            self.assertEqual(r['bindings'][i][t],('missing',j))
        for i in score.VIEWS:
            self.assertEqual(len(r['bindings'][i]),61)
            for t,(source,j) in enumerate(r['bindings'][i]):
                key = {'pilot':before,'missing':after}[source][j]
                self.assertEqual(key,prep.key(score.pose(i,t)))

    def test_equal_pixels_are_not_equal_experiments(self):
        # Same trees and positions, different actual object creation and visit IDs.
        self.assertEqual(self.pilot['frames']['00110.png'],self.pilot['frames']['00111.png'])
        self.assertNotEqual(prep.key(score.pose(46,30)),prep.key(score.pose(47,30)))
        # Same train position, but only cue 57 puts a real screen at the exit.
        self.assertEqual(prep.state(56,0),prep.state(57,0))
        self.assertNotEqual(prep.key(score.pose(56,0)),prep.key(score.pose(57,0)))

    def test_missing_pilot_evidence(self):
        changed = deepcopy(self.pilot)
        changed['checks'][107]['state']['active'] = True
        self.assertRaisesRegex(ValueError,'Pilot pose 107',prep.native,self.d,changed)
        changed = deepcopy(self.pilot)
        changed['frames']['00109.png'] = 'a'*64
        self.assertRaisesRegex(ValueError,'Pilot state mismatch',prep.native,self.d,changed)

    def test_clock_and_shadow(self):
        g = self.report['game']
        self.assertEqual([g[k]['outputFrames'] for k in ('G1','G2')],[310,160])
        self.assertEqual([sum(g[k]['minEnglishFramesByLine']) for k in ('G1','G2')],[224,107])
        self.assertEqual(g['G2']['shadeFrame'],4489)
        self.assertEqual(g['G2']['shadePts'],4489*1001)
        self.assertEqual(g['G2']['targetOutputIndex'],2*(4489-4442))
        for target in (87,108):
            copy = deepcopy(self.d)
            copy['syncProposal']['shade']['targetOutputIndex'] = target
            self.assertRaisesRegex(ValueError,'Shadow sample',prep.game,copy,self.get)
        for field,value in [('sourceFrames',[4442,4523]),('local',[17,97]),('confirmed',True)]:
            copy = deepcopy(self.d)
            copy['gameCandidates']['G2'][field] = value
            self.assertRaisesRegex(ValueError,'G2',prep.game,copy,self.get)

    def test_anchors_are_whole_and_ordered(self):
        anchors = self.report['events']
        self.assertEqual({i:x['tick'] for i,x in anchors.items()},
                         {11:27,45:54,55:None,61:30,63:45,66:45,68:30})
        self.assertEqual([anchors[i]['wordIndex'] for i in (45,55,66)],[3,0,4])
        self.assertEqual(anchors[66]['context'],'두 채')
        for i,text in [(45,'십삼 미터에선 남고, 십일 미터에선 꺼져요.'),
                       (45,'십일 미터에선 남고, 십삼미터에선 꺼져요.'),
                       (55,'그늘이지죠.'),(55,'그늘이 그늘이 지죠.'),
                       (66,'두 채를 앞당기면 두 박자,'),(66,'두 박자 앞당기면 입구에서 한 채,')]:
            self.assertRaises(ValueError,prep.anchor,i,text)
        wrong = deepcopy(self.d)
        wrong['syncProposal']['anchors'][1]['tick'] = 53
        self.assertRaisesRegex(ValueError,'Event order',prep.events,wrong)

    def test_release_and_reveal(self):
        self.assertEqual([(v['front'],v['active'],v['changes']) for v in
                          (prep.state(45,k) for k in (0,53,54))],[(-11,True,1),(-11,True,1),(-13,False,2)])
        self.assertEqual([prep.state(66,k)['completed'] for k in (0,14,15,44,45)],[0,0,1,1,2])
        for i,t in ((61,30),(63,45),(68,30)):
            self.assertTrue(prep.state(i,t-1)['covered'])
            self.assertFalse(prep.state(i,t-1)['showNext'])
            self.assertEqual(prep.state(i,t)['showNext'],i!=63)
            self.assertEqual(prep.state(i,t)['missing'],2 if i==63 else 0)

    def test_tree_coverage_for_spoken_counts(self):
        limits = self.report['proposedEndExclusive']
        self.assertEqual(limits,{22:30,23:30})
        for i,count in [(22,2),(23,4),(24,6)]:
            self.assertEqual({prep.state(i,t)['trees'] for t in range(limits.get(i,61))},{count})
        self.assertEqual(prep.state(22,30)['trees'],4)
        self.assertEqual(prep.state(23,30)['trees'],6)
        self.assertEqual(self.report['quantities']['earlyWithoutSpareMs'],19)


if __name__=='__main__':
    unittest.main()
