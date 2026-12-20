import copy
import unittest
import rush111 as r
from flight111 import ROOT,REPORT,read


class Excerpts(unittest.TestCase):
    def setUp(self):
        self.log=read(REPORT)
        self.job=read(ROOT/'timing-996dbf021151f768298d-a81e17144cb6.json')

    def test_actual(self):
        rows=r.layout(self.job,self.log)
        self.assertEqual([len({v['file']for v in rows if v['shot']==k})for k in r.WINDOWS],[26,37,40])
        self.assertEqual(len({v['frame']for v in rows}),206)
        self.assertTrue(all(x['sourcePts']==y['sourcePts']for x,y in zip(rows[::2],rows[1::2])))

    def test_reject(self):
        for key,value in [('sourceAudio',True),('scale','1/30'),('window','fold'),('sourceOffset',6),
                          ('sourcePts',[]),('id',42)]:
            job=copy.deepcopy(self.job)
            job['cues'][32][key]=value
            with self.assertRaises(ValueError):
                r.layout(job,self.log)

    def test_no_repeat_between_openings(self):
        job=copy.deepcopy(self.job)
        job['cues'][32]['sourcePts'][0]=job['cues'][0]['sourcePts'][-1]
        with self.assertRaises(ValueError):
            r.layout(job,self.log)

    def test_endpoints(self):
        for key,(window,start,stop) in r.WINDOWS.items():
            self.assertTrue(r.selected(window,start) and r.selected(window,stop-1))
            self.assertEqual(r.clock.INSERTS[key][:2],(start,stop-start))
