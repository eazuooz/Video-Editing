import unittest
import numpy as np
from footer103 import VisibleFooter

class TestFooter(unittest.TestCase):
    def setUp(self):
        self.check=VisibleFooter()
        self.base=np.zeros((2160,1080,3),dtype=np.uint8)
        self.base[1920:]=250
        self.visible=self.base[:1920].copy()

    def compare(self):
        self.check(self.visible[1720::3,::3],self.base[1720::3,::3])

    def test_separate_overlay(self):
        self.compare()
        self.assertEqual(self.check.frames,1)

    def test_last_row_stroke(self):
        self.visible[1918,:30]=255
        with self.assertRaisesRegex(ValueError,'stroke'):
            self.compare()

    def test_short(self):
        self.visible=self.visible[:1918]
        with self.assertRaises(ValueError):
            self.compare()

    def test_unknown_canvas(self):
        self.base=self.base[:-3]
        with self.assertRaises(ValueError):
            self.compare()

    def test_other_areas_unchanged(self):
        self.check(self.visible[:384:3,::3],self.base[:384:3,::3])
        self.assertEqual(self.check.frames,0)
        with self.assertRaises(ValueError):
            self.check(self.visible[:384:3,::3],self.base[:381:3,::3])
        with self.assertRaisesRegex(ValueError,'stroke'):
            self.check(self.visible[1480:1720],self.base[1920:2160])
