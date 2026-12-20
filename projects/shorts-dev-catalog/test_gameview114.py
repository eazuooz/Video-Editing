from hashlib import sha256
import unittest
from unittest.mock import patch

from PIL import Image

import gameview114 as g
from series import sha


class FloatFraming(unittest.TestCase):
    def test_wire_and_clock(self):
        shots = g.records()
        self.assertEqual(list(shots), ['G1','G2'])
        for key,shot in shots.items():
            first,end = g.WINDOWS[key]
            self.assertEqual(shot['pts'][end]-shot['pts'][first],3003*(end-first))
            for x,y,w,h in (g.WIDE,g.DETAIL[key]):
                self.assertEqual(w,2*h)
                self.assertTrue(0<=x<x+w<=1920 and 0<=y<y+h<=1080)
            sheet = g.LOG.parent/shot['wide']
            self.assertEqual(sha(sheet),shot['wideSha'])
            gaps=[]
            with Image.open(sheet) as image:
                for j,t in enumerate(shot['detailIndices']):
                    if first<=t<end:
                        _,xy,score=g.wide_estimate(image,key,j)
                        self.assertGreater(score,0)
                        pt=g.safe(key,xy)
                        gaps.append(g.dist(pt,g.position(key,*g.CROSS))*375/1080)
            self.assertEqual(len(gaps),6)
            self.assertGreater(min(gaps),40)

    def test_reject_cross_and_crop(self):
        for name in g.WINDOWS:
            with self.assertRaises(ValueError):
                g.safe(name,g.CROSS)
            with self.assertRaises(ValueError):
                g.safe(name,(1200,500))
        with self.assertRaises(ValueError):
            g.safe('G2',(990,540)) # Arrow would cross the crosshair.

    def test_one_native_exposure_for_both_panels(self):
        im=Image.new('RGB',(1920,1080),'navy')
        i=g.WINDOWS['G2'][0]
        shot=g.records()['G2']
        pts=shot['pts'][i]
        point=dict(pts=pts,xy=[960,496],verified=True)
        with self.assertRaises(ValueError):
            g.panel(im,'G2',i,pts,point)
        im.putpixel(tuple(point['xy']),(255,0,0))
        shot['fullFrameHashes'][i]=sha256(im.tobytes()).hexdigest()
        with patch.object(g,'_shots',return_value={'G2':shot}):
            for lang in ('ko','en'):
                out=g.panel(im,'G2',i,pts,point,lang)
                self.assertEqual(out.size,(984,984))
                x,y=g.position('G2',*point['xy'])
                self.assertGreater(out.getpixel((x+2,y+2))[0],200)
                self.assertEqual(out.getpixel((x-95,y)),(255,209,92))
            for t,mark in ((pts+1,point),(pts,dict(point,pts=pts-3003)),
                           (pts,dict(point,verified=False))):
                with self.assertRaises(ValueError):
                    g.panel(im,'G2',i,t,mark)
            with self.assertRaises(ValueError):
                g.panel(im,'G2',i-1,shot['pts'][i-1],point)
