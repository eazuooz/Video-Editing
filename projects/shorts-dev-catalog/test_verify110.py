"""Verify original, new and mixed attic frames against both measured capture clocks."""
import csv
import unittest

import numpy as np
from PIL import Image

import catalog_decode as decode
import verify110 as check
from series import W, read, sha


class AtticCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shots=read(check.flight.LOG)['shots']
        cls.e=check.cut.Edition(check.edit)
        cls.path=W/check.film110.FIRST
        cls.rows=cls.e.poses
        with (cls.path/'trace.csv').open(encoding='utf-8-sig',newline='') as log:
            cls.table=list(csv.DictReader(log))

    def test_source_and_credit(self):
        doc=check.metadata()
        self.assertEqual(doc['plan'],self.e.h)
        self.assertEqual(doc['gameSource'],read(check.flight.LOG)['source'])
        self.assertEqual(check.assembly(),self.e.timeline)
        self.assertEqual(self.e.qa,check.QA)
        self.assertEqual(self.e.gameIndex[check.COVER]['sourcePts'],342784)
        self.assertTrue(check.game.guide.INK)

    def test_native_probes_and_clock(self):
        track=check.Tracking(self.e)
        self.assertEqual(check.projections(self.table[:5],0,self.rows[0])[0],(491,492))
        for rows in (self.table[:4],self.table[4::-1],self.table[5:10],
                     [dict(self.table[0],rawY='539'),*self.table[1:5]]):
            with self.assertRaises(ValueError):
                check.projections(rows,0,self.rows[0])
        for c in self.e.cues:
            for j in range(c['count']):
                points=track.positions(c,j)
                if 'sourcePts' not in c:
                    self.assertEqual(len(points),5)
                self.assertTrue(all(10<=x<974 and 10<=y<974 for x,y in points))
        self.assertEqual(track.finish()['projections'],40740)
        with self.assertRaises(ValueError):
            track.positions(self.e.cues[0],0)

    def test_actual_game_boundaries(self):
        for name,index,on in (('G1',89,False),('G1',90,True),('G1',130,True),('G1',165,True),
                              ('G1',166,False),('G2',51,False),('G2',52,True),('G2',202,True),
                              ('G2',203,False)):
            shot = self.shots[name]
            pts = shot['pts'][index]
            c = dict(id=shot['cues'][0],shot=name,sourceOffset=index,start=900,sourcePts=[pts])
            row = dict(id=c['id'],shot=name,sourceIndex=index,sourcePts=pts,frame=900,marked=on)
            points = check.gameplay(c,0,row,shot)
            self.assertEqual(len(points),3 if on else 0)
            if name=='G1' and index==check.COVER:
                self.assertEqual(pts,342784)
            for change in (dict(marked=not on),dict(sourcePts=pts+1),dict(sourceIndex=index+1)):
                with self.assertRaises(ValueError):
                    check.gameplay(c,0,dict(row,**change),shot)

    def test_pilot_camera_title_and_caption_failures(self):
        path = self.path/'00000.png'
        self.assertEqual(sha(path),self.e.engine['hashes'][path.name])
        points = check.projections(self.table[:5],0,self.rows[0])
        with Image.open(path) as image:
            ref = np.asarray(check.edit.base.guide.panel(image,self.rows[0]),dtype=np.int16)
        # Use the actual full attic square. No encoding, GPU work or output.
        native = decode.chroma_reference(ref)
        c = dict(id=3,shot='D1')
        base = np.asarray(check.edit.label(c,self.e.plan['lines'][2]))
        full = base[:1920].copy()
        full[396:1380,48:1032] = native
        def probe(burn):
            return decode.check_frame(full,base,burn,False,ref,native,points,False)
        self.assertLess(probe(False)['error'],5)
        with self.assertRaises(ValueError):
            probe(True)
        full[1480:1720] = base[1920:2160]
        self.assertEqual(probe(True)['tile'],0)
        with self.assertRaises(ValueError):
            probe(False)
        for area in [np.s_[:384],np.s_[396:456],np.s_[948:1380,108:972]]:
            saved = full[area].copy()
            full[area] = 0
            with self.assertRaises(ValueError):
                probe(True)
            full[area] = saved
        x,y = points[-1]
        full[396+y-10:397+y+10,48+x-10:49+x+10] ^= 255
        with self.assertRaises(ValueError):
            probe(True)


if __name__=='__main__':
    unittest.main()
