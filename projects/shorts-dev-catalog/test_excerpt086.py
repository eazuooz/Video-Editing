"""A locally playable excerpt must end after a complete movie-data box."""
import struct
import unittest
from excerpt086 import prefix

def box(kind, size=12):
    return struct.pack('>I4s',size,kind)+bytes(size-8)

class Boundaries(unittest.TestCase):
    def setUp(self):
        self.header=box(b'ftyp')+box(b'moov')+box(b'sidx')
        self.part=box(b'moof')+box(b'mdat',51)

    def test_only_complete_pairs(self):
        data=self.header+3*self.part+self.part[:-1]
        self.assertEqual(prefix(data),[len(self.header)+k*len(self.part)for k in (1,2,3)])

    def test_missing_moof(self):
        data=self.header+box(b'mdat')+self.part[:-2]
        with self.assertRaises(AssertionError):
            prefix(data)

    def test_impossible_size(self):
        data=self.header+struct.pack('>I4s',0,b'moof')
        with self.assertRaises(AssertionError):
            prefix(data)
