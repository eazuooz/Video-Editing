"""Tests use exact clocks and the revision metadata, no production worker."""
import unittest
from fractions import Fraction
import revision_windows as rev

class RevisedWindows(unittest.TestCase):
    def test_crops_and_cue_coverage(self):
        for n,pin in rev.DRAFT.items():
            path=rev.P/f'drafts/{n}-revision-20261230.json'
            self.assertEqual(rev.sha(path),pin)
            plan=rev.read(path)
            shots=plan['gameCandidates']
            self.assertEqual(set(shots),{'G1','G2','G3'})
            for k,r in shots.items():
                self.assertEqual(rev.INPUTS[r['clip']][0],n)
                req=rev.view(r)
                self.assertEqual(req['cues'],[x['id'] for x in plan['lines'] if x['shot']==k])
                self.assertEqual(req['viewport'][1:],[0,1080,1080])
                x,y,w,h=r.get('previousCrop',r.get('oldCrop'))
                self.assertLessEqual(req['viewport'][0],x)
                self.assertGreaterEqual(req['viewport'][0]+1080,x+w)
                self.assertFalse(req['confirmed'])
                self.assertEqual(req['end']-1,r['sourceSec'][1])
                self.assertEqual(req['start']+1,r['sourceSec'][0])
    def test_outside_source_rejected(self):
        for bad in [[1220,0,708,708],[0,85,1080,1000],[0,0,1200,700]]:
            with self.assertRaises(ValueError):
                rev.view(dict(oldCrop=bad))
    def test_keep_boundary_context(self):
        t=rev.field.clock(list(range(600)),Fraction(1,60),0)
        cut=rev.field.window(dict(start=1,end=3),t,[])
        self.assertEqual(cut['pts'],list(range(60,180)))
        with self.assertRaises(ValueError):
            rev.field.window(dict(start=3.05,end=5),t,[cut])
    def test_no_replacing_part_on_retry(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        rev.disk()
        with TemporaryDirectory() as root:
            path=Path(root)/'test.json'
            rev.save_new(path,dict(clip='original'))
            with self.assertRaises(FileExistsError):
                rev.save_new(path,{})
            self.assertEqual(rev.read(path),dict(clip='original'))

if __name__=='__main__':unittest.main()
