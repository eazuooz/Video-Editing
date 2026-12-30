"""Read-only text receipts and CPU models. No calls to pilot.prepare or capture."""
from copy import deepcopy
import json
import unittest

import prep127 as p


class Harbour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = p.plan()
        cls.d,cls.base,cls.pilot,cls.lead,cls.row,cls.old,cls.edit = p.documents()

    def test_draft_and_engine_choices(self):
        self.assertTrue(self.plan['localReviewOnly'] and self.plan['holds'])
        self.assertFalse(self.plan['approved'] or self.plan['mediaRead'] or self.plan['voiceTimed'])
        json.dumps(self.plan,allow_nan=False)
        for name in ('game.mp4','00000.png','sheet.jpg','127.wav'):
            self.assertRaisesRegex(ValueError,'Text only',p.read,name,'')
        self.assertRaisesRegex(ValueError,'Stale',p.read,__file__,'')
        self.assertRaises(ValueError,p.lesson,dict(self.d,scriptLocked=True),self.base)
        self.assertRaises(ValueError,p.lesson,dict(self.d,humanApproved=True),self.base)
        d = deepcopy(self.d)
        d['experiments'][19]['why'] = 'Unity'
        self.assertRaisesRegex(ValueError,'D20',p.lesson,d,self.base)
        d = deepcopy(self.d)
        d['lines'][14]['shot'] = 'D5'
        self.assertRaisesRegex(ValueError,'Cue 15',p.lesson,d,self.base)

    def test_ordered_reference(self):
        for field,value in [('refWords0',[53,63]),('refSec',[29.24,35.12]),('catalogShots',['D16','D17'])]:
            d = deepcopy(self.d)
            d['reference']['beats'][5][field] = value
            self.assertRaisesRegex(ValueError,'Beat',p.reference,d,self.lead,self.row)
        d = deepcopy(self.d)
        d['reference']['beats'][-1]['cues'][1] = 66
        self.assertRaises(ValueError,p.reference,d,self.lead,self.row)

    def test_words_and_signals(self):
        found = self.plan['wordRanges']
        self.assertEqual([x['words'] for x in found[63]],['노란 배의','다섯 장'])
        self.assertEqual([x['words'] for x in found[65]],['막히자마자','정지 명령을'])
        for bad in ('노란 배의 정지 명령은 다섯 장면 뒤예요.','노란 배의 다섯 장 다섯 장','다섯 장 노란 배의'):
            d = deepcopy(self.d)
            d['lines'][62]['ko'] = bad
            self.assertRaisesRegex(ValueError,'Whole phrase 63',p.lesson,d,self.base)
        self.assertEqual([p.score.pose(i,t)['clock'] for i,t in
                          ((62,29),(62,30),(63,60),(64,0),(64,30),(65,60))],[0,1,6,0,1,6])

    def test_source_separation(self):
        for name,a,b,target,offset in [('G1',2068,2127,2088,20),('G2',3576,3969,3753,177)]:
            x = self.plan['game'][name]
            self.assertEqual(x['sourceFrames'],[a,b])
            self.assertEqual(x['sourcePts'],[256*a,256*b])
            self.assertEqual([x['targetFrame'],x['targetPts'],x['targetOutputIndex']],[target,256*target,offset])
            self.assertTrue(x['targetInDetail'] and not x['confirmed'])
            self.assertLessEqual(sum(x['minEnglishFramesByLine']),x['outputFrames'])
        for field,value in [('range',[1890,2127]),('cover',2110),('confirmed',True),('trigger',1)]:
            d = deepcopy(self.d)
            d['gameCandidates']['G1'][field] = value
            self.assertRaisesRegex(ValueError,'G1',p.game,d,self.lead,self.row,self.old,self.edit)
        edit = deepcopy(self.edit)
        edit['shots'][1]['b'] += 12
        self.assertRaisesRegex(ValueError,'Sibling overlap',p.game,self.d,self.lead,self.row,self.old,edit)
        d = deepcopy(self.d)
        d['lines'][1]['en'] = 'This line will not fit in the crop.'
        self.assertRaisesRegex(ValueError,'G1',p.game,d,self.lead,self.row,self.old,self.edit)

    def test_counts_are_not_durations(self):
        q = self.plan['quantities']
        self.assertEqual([q['directed'],q['selected'],q['totalMatches']],[[999000,31712],[35,12],11354])
        self.assertEqual([q['peaks'],q['decisionTotals']],[[1000,167],[1000,1000]])
        self.assertEqual(q['decisionSeries'][1], [167,167,167,167,166,166])
        self.assertEqual(q['simulationFrames']['lateByFrames'],5)
        for field,value in [('gameInternals',True),('measuredMilliseconds',True),('localTests',11354)]:
            self.assertRaises(ValueError,p.quantities,dict(self.pilot['model'],**{field:value}))

    def test_no_restarted_sweeps(self):
        for first in (13,36):
            rows = [self.plan['nativeRanges'][k] for k in (first,first+1)]
            self.assertEqual([t for _,a,b in rows for t in range(a,b)],list(range(61)))
            d = deepcopy(self.d)
            d['sweeps'][str(first+1)][1] = 30
            self.assertRaises(ValueError,p.lesson,d,self.base)

    def test_native_integrity(self):
        proof = deepcopy(self.pilot)
        proof['checks'][11]['lamps'] += 1
        self.assertRaisesRegex(ValueError,'Camera or trace 11',p.native,self.d,proof)
        proof = deepcopy(self.pilot)
        proof['frames']['00004.png'] = 'a'*64
        self.assertRaisesRegex(ValueError,'Raster mismatch',p.native,self.d,proof)
        key = lambda i,t:p.key(p.score.pose(i,t))
        self.assertNotEqual(key(3,0),key(66,0))
        self.assertNotEqual(key(51,0),key(54,0))
        self.assertNotEqual(key(16,30),key(17,30))
        self.assertNotEqual(key(33,60),key(34,0))
        self.assertEqual(key(62,30),key(65,0))
        self.assertEqual(key(63,60),key(65,60))
        self.assertRaises(ValueError,p.key,dict(p.score.pose(63,60),clock=5))

    def test_all_bindings(self):
        r = self.plan
        self.assertEqual((r['fullTicks'],r['pilotTicks']),(3660,2560))
        self.assertEqual((r['fullStates'],r['pilotStates'],r['missingStates']),(1221,121,1100))
        pilot = p.score.poses()
        missing = [p.score.pose(i,t) for i,t in r['toFilm']]
        self.assertEqual(len(set(map(p.key,missing))),len(missing))
        self.assertFalse(set(map(p.key,pilot)) & set(map(p.key,missing)))
        used = set()
        for cue,(i,a,b) in r['nativeRanges'].items():
            for tick,(kind,index) in zip(range(a,b),r['bindings'][cue],strict=True):
                expected = p.score.pose(i,tick)
                actual = {'pilot':pilot,'missing':missing}[kind][index]
                self.assertEqual(p.key(expected),p.key(actual))
                self.assertEqual(p.camera(expected),p.camera(actual))
                if kind=='missing':
                    used.add(index)
        self.assertEqual(used,set(range(1100)))


if __name__=='__main__':
    unittest.main()
