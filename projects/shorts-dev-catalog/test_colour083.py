"""Use a synthetic high-frequency swatch and two intentional edits as controls."""
import unittest
import av
import numpy as np
from verify083 import chroma_reference, patch_errors


class MasterColour(unittest.TestCase):
    def setUp(self):
        canvas = np.full((1920,1080,3), 30, dtype=np.uint8)
        self.square = canvas[478:1380,89:991]
        self.square[375:425,375:425:2] = (238,40,96)
        self.square[375:425,376:425:2] = (8,197,244)
        yuv = av.VideoFrame.from_ndarray(canvas,format='rgb24').reformat(format='yuv420p',dst_colorspace='ITU709')
        self.decode = yuv.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
        self.native = chroma_reference(self.square)

    def test_square_preserves_chroma_phase(self):
        raw,y,c = patch_errors(self.decode,self.square,self.native,[(400,400)])[0]
        self.assertGreater(raw,17)
        self.assertLess(y,2)
        self.assertLess(c,.1)

    def test_wrong_position_and_wrong_hue_fail(self):
        for broken in (np.roll(self.decode,50,axis=0), self.decode[:,:,[1,2,0]]):
            _,_,c = patch_errors(broken,self.square,self.native,[(400,400)])[0]
            self.assertGreater(c,13)

    def test_darkened_patch_fails(self):
        _,y,_ = patch_errors(self.decode//2,self.square,self.native,[(400,400)])[0]
        self.assertGreater(y,10)
