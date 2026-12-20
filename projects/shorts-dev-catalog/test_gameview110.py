import unittest

import numpy as np
from PIL import Image

import flight110 as flight
import gameview110 as view
from series import read


class AtticSourceTests(unittest.TestCase):
    def test_review_locations(self):
        report = view.study()
        self.assertFalse(report['selected'] or report['nativeOverlayReviewed'])
        for name,first,last,count in [('G1',90,165,204),('G2',52,202,360)]:
            item = report['measurements'][name]
            self.assertEqual([count,first,last,last-first+1],
                             [item[k] for k in ('count','first','last','marked')])
            for index in range(count):
                self.assertEqual(view.focus(name,index) is not None,first<=index<=last)

    def test_detail_sheets_are_not_native_frames(self):
        for name,shot in read(flight.LOG)['shots'].items():
            with Image.open(flight.LOG.parent/(name+'-detail.jpg')) as sheet:
                for k,j in enumerate(shot['detailIndices']):
                    x,y = k%3*420,k//3*438
                    crop = sheet.crop((x,y,x+420,y+420))
                    with self.assertRaises(ValueError):
                        view.panel(crop,name,j,shot['pts'][j])
                    # Test layout in memory only. The entire image area must be untouched.
                    square = view._compose(crop,name,j)
                    expected = crop.resize((864,864),Image.Resampling.LANCZOS)
                    self.assertEqual(square.crop((60,60,924,924)).tobytes(),expected.tobytes())
                    for strip in (square.crop((0,60,60,924)),square.crop((924,60,984,924)),
                                  square.crop((0,924,984,984))):
                        self.assertEqual(len(strip.getcolors(20000))>1,view.focus(name,j) is not None)

    def test_displaced_or_unusable_exposure(self):
        black = Image.new('RGB',(1920,1080))
        for name in ('G1','G2'):
            j = view.TRACKS[name][0][0]
            pts = flight.packets()[name][j]
            for t in (pts,pts+1,float(pts)):
                with self.assertRaises(ValueError):
                    view.panel(black,name,j,t)
            with self.assertRaises(ValueError):
                view.contrast(np.zeros((864,864,3),np.uint8),name,j)
            for bad in (-1,True,1.0,flight.TOTALS[name]):
                with self.assertRaises(ValueError):
                    view.focus(name,bad)


if __name__=='__main__':
    unittest.main()
