import unittest
from pathlib import Path
import tempfile
from PIL import Image
import focus110 as f


class Focus(unittest.TestCase):
    def test_all_headings_fit(self):
        plan=f.read(f.P/'plans/110.json')
        for line in plan['lines']:
            i=line['id']
            s=dict(ko=line['ko'])
            a=f.base.label(line,s)
            b=f.label(line,s)
            with self.subTest(i=i):
                f.verify_change(a,b,i)
        self.assertEqual(len(f.QUESTIONS),6)

    def test_reject_other_text_or_moved_caption(self):
        a=Image.new('RGB',(1080,2160))
        b=a.copy()
        b.putpixel((70,335),(255,255,255))
        with self.assertRaises(ValueError): f.verify_change(a,a,48)
        with self.assertRaises(ValueError): f.verify_change(a,b,6)
        f.verify_change(a,b,48)
        b.putpixel((70,2040),(100,100,100))
        with self.assertRaises(ValueError): f.verify_change(a,b,48)

    def test_protect_audio_and_sheets(self):
        with tempfile.TemporaryDirectory(dir=f.W) as root:
            a,b=Path(root)/'source',Path(root)/'dest'
            a.write_bytes(b'first')
            key=f.sha(a)
            with self.assertRaises(ValueError): f.transfer(a,b,'other')
            self.assertFalse(b.exists())
            f.transfer(a,b,key)
            f.transfer(a,b,key)
            b.write_bytes(b'different')
            with self.assertRaises(ValueError): f.transfer(a,b,key)
            self.assertEqual(b.read_bytes(),b'different')
