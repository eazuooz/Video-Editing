import json
import unittest
from unittest.mock import patch

import capture_labs as labs
import capture_studies as studies
from series import W


class SupplementaryCameras(unittest.TestCase):
    def test_private_scope(self):
        self.assertIsNot(labs.worker,studies)
        self.assertEqual(set(studies.PILOT),{117,118,119,120})
        self.assertEqual(set(labs.worker.PILOT),{121,122,123,124})
        self.assertIs(labs.worker.capture.__globals__['inventory'],labs.inventory)
        self.assertIs(labs.worker.capture.__globals__['prepare'],labs.prepare)
        with self.assertRaises(ValueError):
            labs.prepare(119)

    def test_split_route(self):
        a = [('pilot',0)]*20
        b = [('missing',0)]*20
        c = [('pilot',1)]*21
        plan = dict(nativeRanges={62:[64,0,20],63:[64,20,40],64:[64,40,61]},
                    bindings={62:a,63:b,64:c},toFilm=[[64,20]])
        route = labs.states(plan,{64},2,1)
        self.assertEqual([route[64,t] for t in (19,20,39,40)],[a[-1],b[0],b[-1],c[0]])
        for spans in ([64,19,39],[64,21,41],[64,20,39]):
            plan['nativeRanges'][63] = spans
            with self.assertRaises(ValueError):
                labs.states(plan,{64},2,1)

    def test_no_duplicate_or_invalid_frames(self):
        for target,ref in ((0,('missing',0)),(1,('missing',1)),(1,('pilot',2)),(1,('missing',False))):
            with self.subTest(target=target,ref=ref),self.assertRaises(ValueError):
                labs.states(dict(bindings={4:[('pilot',0),ref]+[('pilot',0)]*59},toFilm=[[4,target]]),{4},2,1)

    def test_camera_reversal(self):
        pose = dict(id=5,view=1,tick=29)
        trace = [dict(pose,frame=0,panel=j) for j in (0,1)]
        for n in (122,123):
            labs.check_trace(n,[pose],trace)
            for bad in (trace[::-1],trace[:1],[trace[0],dict(trace[1],tick=30)]):
                with self.assertRaises(ValueError):
                    labs.check_trace(n,[pose],bad)
        for n in (121,124):
            labs.check_trace(n,[pose],[dict(pose,serial=0)])
            with self.assertRaises(ValueError):
                labs.check_trace(n,[pose],[dict(pose,serial=1)])

    def test_proposals(self):
        for n,expected in ((121,533),(122,722),(123,2042),(124,1298)):
            with self.subTest(n=n),patch.object(labs.worker,'scope'),patch.object(labs.worker,'reserve',side_effect=AssertionError):
                key,spec,settings,frames = labs.prepare(n)
                self.assertEqual(len(key),16)
                self.assertEqual(len(frames),[249,168,236,263][n-121])
                self.assertEqual(spec['count'],expected+int(n==124))
                self.assertFalse(spec['visualReview'] or spec['voiceTimed'])
                self.assertEqual('.map' in settings,n==123)
                rows = [json.loads(s) for s in settings['.jsonl'].splitlines()]
                self.assertEqual(len(rows),spec['count'])
                self.assertEqual(len({(s['id'],s['tick']) for s in rows}),spec['count'])
                if n==124:
                    calibration = (W/labs.PILOT[n]).with_suffix('.jsonl').read_bytes().splitlines()[0]
                    self.assertEqual(rows[0],json.loads(calibration))
                    self.assertNotIn(rows[0],rows[1:])


if __name__=='__main__':
    unittest.main()
