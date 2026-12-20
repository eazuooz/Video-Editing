"""Offline regression checks with the recorded pilot and actual gameplay timestamps."""
import unittest

import numpy as np
from PIL import Image

import catalog_decode as decode
import edit106
import film106
import flight106
import guide106
import pilot106
from series import W, read, sha
import verify106 as check


class VerifyArc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shots = read(flight106.LOG)['shots']
        cls.path = W/'recovery106-6bbd60c4cb4633f1'
        cls.rows = pilot106.frames('pilot')
        digest,_,cls.table = film106.trace_rows(cls.path,cls.rows)
        if digest!=read(guide106.REVIEW)['trace']:
            raise ValueError('Changed pilot')

    def test_source_and_credit(self):
        doc = check.metadata()
        self.assertEqual(doc['plan'],read(edit106.rush.INPUT)['plan'])
        self.assertEqual(doc['gameSource'],read(flight106.LOG)['source'])

    def test_dual_projections(self):
        self.assertEqual(len(self.rows),288)
        for i,pose in enumerate(self.rows):
            points = check.projections(self.table[i*2:i*2+2],i,pose)
            self.assertEqual(len(points),6)
            self.assertTrue(all(60<=x<924 and 60<=y<492 for x,y in points[:3]))
            self.assertTrue(all(60<=x<924 and 552<=y<984 for x,y in points[3:]))
        self.assertEqual(check.projections(self.table[:2],0,self.rows[0])[0],(218,288))
        for rows in (self.table[:1],self.table[1::-1],self.table[2:4]):
            with self.assertRaises(ValueError):
                check.projections(rows,0,self.rows[0])

    def test_actual_game_boundaries(self):
        for name,index,on in (('G1',47,True),('G1',48,False),('G1',83,False),('G1',84,True),
                              ('G1',130,True),('G1',139,True),('G1',140,False),('G2',42,False),
                              ('G3',71,False),('G3',72,True),('G3',155,True),('G3',156,False)):
            shot = self.shots[name]
            pts = shot['pts'][index]
            c = dict(id=shot['cues'][0],shot=name,sourceOffset=index,start=900,sourcePts=[pts])
            row = dict(id=c['id'],shot=name,sourceIndex=index,sourcePts=pts,frame=900,marked=on)
            points = check.gameplay(c,0,row,shot)
            self.assertEqual(len(points),3 if on else 0)
            if name=='G1' and index==check.COVER:
                self.assertEqual(pts,67985)
            for change in (dict(marked=not on),dict(sourcePts=pts+1),dict(sourceIndex=index+1)):
                with self.assertRaises(ValueError):
                    check.gameplay(c,0,dict(row,**change),shot)

    def test_pilot_camera_title_and_caption_failures(self):
        path = self.path/'00000.png'
        self.assertEqual(sha(path),read(guide106.REVIEW)['images'][path.name])
        points = check.projections(self.table[:2],0,self.rows[0])
        with Image.open(path) as image:
            ref = np.asarray(guide106.panel(image,self.rows[0]),dtype=np.int16)
        # Use the actual camera pair. No encoding, GPU work or output.
        native = decode.chroma_reference(ref)
        c = dict(id=3,shot='D1')
        base = np.asarray(edit106.label(c,dict(ko='여기 똑같이 기울어진 화물대가 있어요.')))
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
