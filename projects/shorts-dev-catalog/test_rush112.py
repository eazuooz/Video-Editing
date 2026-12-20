import copy
import unittest

import rush112 as r


class GameClips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job=r.read(r.ROOT/r.read(r.f.GATE)['timingPath'])
        cls.log=r.read(r.f.REPORT)

    def test_cfr(self):
        rows=r.layout(self.job,self.log)
        self.assertEqual(612,len(rows))
        self.assertEqual(len({z['file']for z in rows}),306)
        self.assertEqual([z['id']for z in rows if z['sourcePts']==r.FIRST_HOLE],[29,30])
        for k,(a,b)in r.WINDOWS.items():
            shots=[z for z in rows if z['window']==k]
            self.assertEqual([z['sourceIndex'] for z in shots[::2]], list(range(a,b)))
            self.assertEqual([z['sourcePts']for z in shots[::2]],[z['sourcePts']for z in shots[1::2]])

    def test_reject_drift_replay_or_unmuted_insert(self):
        for i,key,value in ((29,'sourceAudio',True),(30,'start',3079),(2,'sourceOffset',0)):
            job=copy.deepcopy(self.job)
            job['cues'][i-1][key]=value
            with self.subTest(i=i),self.assertRaises((ValueError,AssertionError,RuntimeError)):
                r.layout(job,self.log)

    def test_preview_span(self):
        self.assertTrue(all(r.selected(k,j)for k,(a,b) in r.WINDOWS.items()for j in (a,b-1)))
        self.assertTrue(all(r.selected('G2a',i) for i in (127,128,129)))
