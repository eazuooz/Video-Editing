"""Read-only tests for the 116 revision. Only Python sources and JSON records are read."""
from copy import deepcopy
from fractions import Fraction
import unittest
from unittest.mock import patch

import revision116 as r
import score116 as score


class Revision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.revision=r.record()
        cls.base=r.original()
        cls.result=r.proposal()
        cls.field=r.pinned(r.P/'trials/116-field-review-v1.json',cls.revision['fieldStudy'])
        cls.log=r.pinned(r.Q/cls.revision['candidate'],cls.revision['framesSha'])

    def test_read_only_and_complete(self):
        with patch.object(r.Path,'open',autospec=True,side_effect=self._open_json_or_code):
            obj=r.proposal()
        self.assertEqual(obj,self.result)
        before=deepcopy(self.base['lines'])
        updated=r.apply_lines(before)
        self.assertEqual(before,self.base['lines'])
        self.assertEqual(updated,self.result['lines'])
        self.assertEqual([v['id'] for v in updated],list(range(1,65)))
        self.assertEqual([i for i,(a,b) in enumerate(zip(before,updated),1) if a!=b],list(r.IDS))
        for x,y in zip(before,updated,strict=True):
            self.assertEqual(x['shot'],y['shot'])
            for lang in ('ko','en'):
                self.assertEqual(x[lang]!=y[lang],x['id'] in r.IDS)
        updated[5]['ko']=''
        self.assertEqual(before,self.base['lines'])

    _open_file=r.Path.open

    @staticmethod
    def _open_json_or_code(path,mode='r',*args,**kwargs):
        if mode!='rb' or path.suffix not in ('.json','.py'):
            raise AssertionError('Unexpected I/O in read-only revision')
        return Revision._open_file(path,mode,*args,**kwargs)

    def test_original_pins_and_preconditions(self):
        with self.assertRaises(ValueError):
            r.pinned(r.BASE,r.REV_SHA)
        for i,k,value in ((1,'ko','다른 질문'),(58,'en','Changed'),(57,'shot','D14'),
                          (41,'ko','changed outside the revision'),(12,'id',13)):
            before=deepcopy(self.base['lines'])
            before[i-1][k]=value
            with self.assertRaises(ValueError):
                r.apply_lines(before)
        with self.assertRaises(ValueError):
            r.apply_lines(self.result['lines'])

    def test_reject_partial_or_edited_replacements(self):
        changes=self.revision['changes']
        for bad in (changes[:-1],changes[::-1],changes+[changes[-1]]):
            with self.assertRaises(ValueError):
                r.apply_lines(self.base['lines'],bad)
        for key in ('before','after'):
            bad=deepcopy(changes)
            bad[0][key]['en']='Which way does the grass wave?'
            with self.assertRaises(ValueError):
                r.apply_lines(self.base['lines'],bad)
        bad=deepcopy(changes)
        del bad[1]['after']['ko']
        with self.assertRaises(ValueError):
            r.apply_lines(self.base['lines'],bad)

    def test_game_is_still_a_candidate(self):
        d=self.result
        self.assertEqual(d['priorClip'],self.base['clip'])
        self.assertEqual(d['clip'],'FZysTBC5850')
        self.assertIn('Gameplay #1',d['credit']['title'])
        self.assertTrue(d['credit']['url'].endswith(d['clip']))
        self.assertNotIn('gameShots',d)
        self.assertFalse(any(d[k] for k in (*r.HOLDS,'scriptLocked','voiceTimed','finalCapture')))
        self.assertEqual(d['titleCandidate'].count('#'),5)
        self.assertEqual({x['id'] for x in d['lines'] if x['shot'][0]=='G'},set(score.GAME))
        self.assertIn('붉은 풀',d['lines'][1]['ko'])
        self.assertIn('red grass',d['lines'][1]['en'])
        self.assertIn('실험',d['lines'][2]['ko'])
        self.assertIn('실험',d['lines'][28]['ko'])
        self.assertIn('실험',d['lines'][58]['ko'])
        for i in score.GAME:
            line=d['lines'][i-1]
            for term in ('물결','바람','흐르','셰이더','wave','wind','ripple','shader'):
                self.assertNotIn(term,line['ko']+line['en'].lower())

    def test_recorded_intervals(self):
        expected={'G1':('G1b',13466453,13528515,62,[21,41],[110,125,141,157]),
                  'G2':('G2b',17849832,17917900,68,[31,37],[90,109,127,145])}
        for name,(key,start,end,count,split,detail) in expected.items():
            item=self.result['gameCandidates'][name]
            self.assertTrue(item['hold'] and not item['confirmed'])
            self.assertEqual(item['clip'],self.result['clip'])
            self.assertEqual((item['candidate'],item['pts'],item['count']),(key,[start,end],count))
            self.assertEqual(item['lastPts']+1001,end)
            self.assertEqual([j for j,_ in item['detail']],detail)
            times=[self.result['suggestedTiming'][str(i)] for i in item['cues']]
            self.assertEqual([t['sourceFrames'] for t in times],split)
            self.assertAlmostEqual(item['duration'],float(Fraction(end-start,30000)))
            self.assertAlmostEqual(sum(t['seconds'] for t in times),item['duration'],places=5)
            self.assertLessEqual(max(t['enCharsPerSecond'] for t in times),18)

    def test_boundary_context_and_metadata_drift(self):
        for field in ('pts','local','guardedLocal','viewport'):
            bad=deepcopy(self.revision)
            bad['gameCandidates']['G1'][field][-1]+=1
            with self.assertRaises(ValueError):
                r.game_evidence(bad,self.field,self.log,self.result['lines'])
        for field,value in [('source','bad'),('credit',{}),('confirmed',True),('guardFrames',0)]:
            bad=dict(self.log,**{field:value})
            with self.assertRaises(ValueError):
                r.game_evidence(self.revision,self.field,bad,self.result['lines'])
        start,stop=self.result['gameCandidates']['G1']['pts']
        overlap={'start':(start-1001)/30000,'end':start/30000}
        with self.assertRaisesRegex(ValueError,'Overlap'):
            r.game_evidence(self.revision,self.field,dict(self.log,excluded=[overlap]),self.result['lines'])
        late={'start':stop/30000,'end':(stop+1001)/30000}
        with self.assertRaisesRegex(ValueError,'Overlap'):
            r.game_evidence(self.revision,self.field,dict(self.log,excluded=[late]),self.result['lines'])

    def test_omit_before_behind(self):
        for tick,partial,submit,behind,triangles in ((24,1,1,0,1280),(25,0,0,0,1152),
                                                     (51,0,0,0,1152),(52,0,0,1,1152)):
            row=score.pose(57,tick)
            self.assertEqual((row['partial'][3],row['submit'][3],row['behind'][3],row['triangles']),
                             (partial,submit,behind,triangles))
        self.assertIn('화면 밖',self.result['lines'][56]['ko'])
        self.assertNotIn('behind',self.result['lines'][56]['en'])
        self.assertIn('그다음',self.result['lines'][57]['ko'])
        self.assertIn('later',self.result['lines'][57]['en'])
        self.assertEqual(score.pose(58,0)['behind'][3],1)

    def test_retime_does_not_hard_code_25_or_52(self):
        for last,a,b in ((30,13,26),(60,25,52),(90,37,77),(119,48,102)):
            result=r.transitions(last)
            self.assertEqual((result['firstOmitted'],result['fullyBehind']),(a,b))
            self.assertEqual([score.pose(57,t,last)['submit'][3] for t in (a-1,a)],[1,0])
            self.assertEqual([score.pose(57,t,last)['behind'][3] for t in (b-1,b)],[0,1])
        for t in (False,0,1,-1,44.5):
            with self.assertRaises(ValueError):
                r.transitions(t)

    def test_wrong_timing_or_reverse_crest_is_refused(self):
        proof=r.pinned(r.Q/self.revision['pilot'],self.revision['proof'])
        review=r.pinned(r.P/'trials/116-pilot-review-v1.json',self.revision['pilotStudy'])
        bad=deepcopy(self.revision)
        bad['demonstrations']['D13']['sequence'][1][5]=1
        with self.assertRaises(ValueError):
            r.demo_evidence(bad,review,proof)
        proof['checks'][213]['panels'][0]['marks'][0]['positions'][-1][0]=.40
        with self.assertRaises(ValueError):
            r.demo_evidence(self.revision,review,proof)


if __name__=='__main__':
    unittest.main()
