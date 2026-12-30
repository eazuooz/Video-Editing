"""Read authenticated local text only. No media, Unity, worker or pilot guard."""
from copy import deepcopy
import json
import unittest

import prep123 as prep
import score123 as score


class Passage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = prep.plan()
        cls.d,cls.base,cls.pilot,cls.review,get = prep.documents()
        cls.get = staticmethod(get)

    def test_draft(self):
        self.assertTrue(self.r['localReviewOnly'] and self.r['holds'])
        self.assertFalse(self.r['approved'] or self.r['voiceTimed'] or self.r['mediaRead'])
        json.dumps(self.r,allow_nan=False)
        for path in ('game.mp4','00158.png','take.wav'):
            self.assertRaisesRegex(ValueError,'Text only',prep.read,path,'')
        self.assertRaisesRegex(ValueError,'Stale',prep.read,__file__,'')
        for flag in ('scriptLocked','approvedForNarration','humanApproved'):
            self.assertRaises(ValueError,prep.lesson,dict(self.d,**{flag:True}),self.base)

    def test_three_slices_no_seam_repeat(self):
        r = self.r
        self.assertEqual(list(r['bindings']),[*range(5,61),*range(62,69)])
        self.assertEqual([r['nativeRanges'][i] for i in (62,63,64)],[[64,0,20],[64,20,40],[64,40,61]])
        self.assertEqual([len(r['bindings'][i]) for i in (62,63,64)],[20,20,21])
        self.assertEqual([r['missingByCue'][i] for i in (62,63,64)],[19,19,20])
        self.assertFalse(any(i in (62,63) for i,t in r['toFilm']))
        for bad in ([64,19,40],[64,21,40],[63,20,40],None):
            d = deepcopy(self.d)
            d['lines'][62]['nativeRange'] = bad
            self.assertRaisesRegex(ValueError,'Cue 63',prep.lesson,d,self.base)

    def test_all_resolve(self):
        r = self.r
        self.assertEqual((r['fullTicks'],r['pilotTicks']),(3721,1599))
        self.assertEqual((r['fullStates'],r['pilotStates'],r['missingStates']),(2216,174,2042))
        known = [prep.key(p) for p in score.pilot()]
        extra = [prep.key(score.scene(i,t)) for i,t in r['toFilm']]
        self.assertEqual(len(set(extra)),len(extra))
        self.assertFalse(set(known)&set(extra))
        for cue,(i,a,b) in r['nativeRanges'].items():
            want = [prep.key(score.scene(i,t)) for t in range(a,b)]
            got = [{'pilot':known,'missing':extra}[k][j] for k,j in r['bindings'][cue]]
            self.assertEqual(want,got)

    def test_render_keys(self):
        def key(i,t):
            return prep.key(score.scene(i,t))
        self.assertEqual(key(64,0),key(64,60))
        self.assertNotEqual(key(64,0),key(64,1))
        self.assertNotEqual(key(36,60),key(37,0))
        self.assertNotEqual(key(46,60),key(47,0))
        self.assertEqual(key(67,60),key(68,0))

    def test_camera_tampering(self):
        proof = deepcopy(self.pilot)
        proof['checks'][10]['panels'][1]['triangles'] += 1
        self.assertRaisesRegex(ValueError,'Pose 10',prep.native,self.d,proof,self.review)
        proof = deepcopy(self.pilot)
        proof['frames']['00002.png'] = 'a'*64
        self.assertRaisesRegex(ValueError,'Native mismatch',prep.native,self.d,proof,self.review)

    def test_game_windows(self):
        g = self.r['game']
        for name,n,t,pts,j,sampled,minimum in [('G1',334,24469,[6216704,6302208],185,True,231),
                                                ('G2',139,8916,[2276608,2312192],23,False,74)]:
            x = g[name]
            self.assertEqual([x['sourcePts'],x['targetPts'],x['targetOutputIndex']],[pts,t*256,j])
            self.assertEqual((x['outputFrames'],x['targetInDetail']),(n,sampled))
            self.assertEqual(sum(x['minEnglishFramesByLine']),minimum)
        for field,value in [('cues',[61,62,63]),('range',[8893,9033]),('confirmed',True),('target',8917)]:
            d = deepcopy(self.d)
            d['gameCandidates']['G2'][field] = value
            self.assertRaisesRegex(ValueError,'G2',prep.game,d,self.get)

    def test_words_and_contact(self):
        r = self.r
        self.assertEqual([x['words'] for x in r['wordRanges'][42]],['한 줄이','사라지죠'])
        self.assertEqual(r['wordRanges'][59][1]['words'],'이백사십 도로')
        self.assertEqual([r['events'][k] for k in ('aperture','contact','overlap','fourTurns')],
                         [[42,9,10,11],[46,60],[47,1],[59,53]])
        for bad in ('한 줄이다가 사라지죠.','사라지죠 한 줄이','한 줄이 한 줄이 사라지죠.'):
            d = deepcopy(self.d)
            d['lines'][41]['ko'] = bad
            self.assertRaisesRegex(ValueError,'Whole phrase 42',prep.lesson,d,self.base)

    def test_motion_and_numbers(self):
        q = self.r['quantities']
        self.assertEqual([q['tiles'],q['rooms'],q['examined'],q['firstStep']],[92,5,[65,5],[1,15]])
        self.assertEqual(q['minCentreCm']-q['radiusCm'],q['bodyClearanceCm'])
        self.assertEqual(round(q['routes']['safe']['angle']),240)
        self.assertEqual(round(q['routes']['safe']['metres'],1),17.6)
        self.assertEqual(self.r['events']['stationaryTicks68'],[0,4,14,18,29,33,42,46,60])


if __name__=='__main__':
    unittest.main()
