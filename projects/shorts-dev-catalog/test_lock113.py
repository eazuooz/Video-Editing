import unittest
from unittest.mock import patch

import lock113 as m
import voice113
from series import read, sha


class Tank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs=m.documents(m.PIN)
        cls.plan=cls.docs[m.PLAN]

    def test_bridge(self):
        self.assertEqual(m.digest(self.plan),self.docs[m.BRIDGE]['planSha'])
        self.assertEqual(m.digest(self.docs[m.BRIDGE]),self.docs[m.TRIAL]['pilotSha'])
        self.assertEqual([x['id'] for x in self.plan['lines']],list(range(1,55)))
        self.assertEqual(set(self.docs[m.BRIDGE]['experiments']),{f'D{i}' for i in range(1,12)})
        self.assertEqual(len(self.plan['refmap']['B63']),8)
        self.assertEqual(voice113.recording.n,113)

    def test_source_and_scope(self):
        self.assertEqual(self.plan['clip'],'RXNSOx_heI4')
        self.assertFalse(any(self.plan[k] for k in ['sourceAudio','uploaded','humanApproved','publicUseConfirmed']))
        previous=0
        for name,ids in [('G1',[1,2,3]),('G2',[27,28]),('G3',[49,50])]:
            shot=self.plan['gameShots'][name]
            self.assertEqual(self.plan['sourceSlots'][name]['cues'],ids)
            self.assertTrue(shot['localScopeChecked'])
            self.assertLess(previous,shot['start'])
            self.assertAlmostEqual(shot['frames'],60*(shot['end']-shot['start']))
            self.assertFalse(shot['publicApproval'] or shot['sourceAudio'])
            previous=shot['end']

    def test_invalid_review(self):
        with self.assertRaises(ValueError):
            m.documents('0'*64)
        with self.assertRaises(ValueError):
            m.pinned(m.REVIEW,sha(m.PROOF))

    def test_source_discontinuity(self):
        rows=read(m.FIELD/'frames.json')['shots']['dive']
        for start,end in [(-1,16),(23,12),(5,16),(0,len(rows['pts'])+1)]:
            with self.assertRaises(ValueError):
                m.cut(rows,start,end)
        for field in ['pts','fullFrameHashes']:
            copy=rows[field][:]
            copy[8]=copy[7]
            with self.assertRaises(ValueError):
                m.cut(dict(rows,**{field:copy}),1,19)

    def test_bad_water_height(self):
        actual=m.pinned
        def wrong_height(file,key):
            data=actual(file,key)
            if file==m.PROOF:
                data['checks'][118]['panels'][0]['heights'][0]=3.87
            return data
        with patch.object(m,'pinned',wrong_height),self.assertRaises(AssertionError):
            m.camera(read(m.REVIEW))

    def test_tank_claim(self):
        self.assertEqual(self.plan['lines'][35]['shot'],'D7')
        self.assertIn('0.15',self.plan['experiments'][10]['result'])
        self.assertIn('−0.02',self.plan['experiments'][7]['result'])
        for s in self.plan['experiments']:
            self.assertTrue(all(engine in s['why'] for engine in ['Unity','Unreal']))


if __name__=='__main__':
    unittest.main()
