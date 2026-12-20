"""Local evidence regression tests. Never acquire a worker or write plans."""
from copy import deepcopy
import unittest

import lock114 as L


class BindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs=L.documents()
        cls.tip=L.read(L.DETAIL)
        cls.shots=L.read(L.focus.REPORT)['shots']
        cls.prior=L.read(L.P/'plans/099.json')['gameShots']
        cls.review=L.read(L.REVIEW)

    def test_closed_set(self):
        plan=self.docs[L.PLAN]
        self.assertEqual(L.digest(plan),'cf8d588e969622c2e9b6a4e8a73030b24f02f56f5ce8fece316631fb00dd1a55')
        self.assertEqual(L.digest(plan),self.docs[L.TRIAL]['lockedPlan'])
        self.assertEqual(L.digest(self.docs[L.BRIDGE]),self.docs[L.TRIAL]['pilotSha'])
        self.assertEqual(L.digest(self.docs[L.PROOF]),self.docs[L.TRIAL]['sha256'])
        self.assertEqual(len(plan['lines']),47)
        self.assertEqual(len(self.docs[L.BRIDGE]['experiments']),11)
        self.assertEqual(len(self.docs[L.TRIAL]['extra']),4)
        self.assertFalse(plan['publicUseConfirmed'] or plan['sourceAudio'] or plan['uploaded'])

    def test_real_tip_windows(self):
        cuts=self.docs[L.PLAN]['gameShots']
        for k,a,b in [('G1',95,48),('G2',94,42)]:
            c=cuts[k]['cuts'][0]
            self.assertEqual((c['frames'],len(c['ring'])),(a,b))
            self.assertEqual(c['pts'],self.shots[k]['pts'][c['first']:c['stop']])
            for row in c['ring']:
                real=self.tip['shots'][k][row['index']]
                self.assertEqual([row['pts'],row['xy']],[real['pts'],real['point']])
                self.assertFalse(real['hold'])

    def test_hold_no_fill(self):
        for left in (10,17,32,47,90,92):
            slot=dict(self.review['slots']['G2'],ring=[left,left+1])
            with self.assertRaisesRegex(ValueError,'Unsafe tip'):
                L.window('G2',slot,self.tip,self.shots['G2'],self.prior)

    def test_crosshair_even_if_flag_removed(self):
        moved=deepcopy(self.tip)
        moved['shots']['G2'][49]['point']=[960,540]
        with self.assertRaisesRegex(ValueError,'Unsafe tip'):
            L.window('G2',self.review['slots']['G2'],moved,self.shots['G2'],self.prior)

    def test_pts_not_frame_ordinal(self):
        moved=deepcopy(self.tip)
        moved['shots']['G1'][44]['pts']+=1
        with self.assertRaisesRegex(ValueError,'Clock'):
            L.window('G1',self.review['slots']['G1'],moved,self.shots['G1'],self.prior)

    def test_prevent_reuse(self):
        with self.assertRaisesRegex(ValueError,'Reuse'):
            L.window('G2',self.review['slots']['G2'],self.tip,self.shots['G2'],
                     {'prior':dict(start=1113,end=1114)})

    def test_lamp_clock(self):
        correct=self.docs[L.PROOF]
        self.assertGreater(correct['minLampDelta'],0)
        self.assertEqual(correct['flags'],[])
        self.assertLess(L.read(L.PRIOR)['minLampDelta'],0)
        times=[correct['probes'][i]['state'] for i in (10,121,131,141)]
        self.assertEqual([v['picture'] for v in times],[1,1,2,2])
        self.assertTrue(all(v['centre']==2 and v['score']==1 for v in times))


if __name__=='__main__':
    unittest.main()
