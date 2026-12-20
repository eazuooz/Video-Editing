"""112 guide tests. Use the real trace and synthetic pixels, never the source PNGs."""
import json
import unittest
from unittest.mock import patch
from PIL import Image, ImageDraw
import guide112 as original
import guide112_v2 as corrected
import score112 as score


class Revision112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Image,'open',side_effect=AssertionError('No image file reads')):
            cls.records=corrected.checked_pilot()

    def test_trace_and_bilingual_manifest(self):
        samples=corrected.KEYFRAMES
        self.assertEqual(len(self.records),129)
        self.assertEqual(sum(len(p['trace']) for p in self.records),258)
        self.assertEqual(len(samples),28)
        self.assertEqual({self.records[j]['pose']['view'] for j in samples},set(range(1,13)))
        self.assertIn(62,samples)
        self.assertIn(70,samples)
        m=corrected.manifest(dict(ko='a'*64,en='b'*64),self.records)
        self.assertEqual(json.loads(json.dumps(m)),m)
        self.assertEqual(m['indices'],list(samples))
        self.assertEqual([f['frame'] for f in m['frames']],list(samples))
        self.assertTrue(all(set(f['captions'])=={'ko','en'} for f in m['frames']))
        self.assertEqual((m['width'],m['canvas'],m['insert']),(375,1080,984))
        self.assertFalse(m['humanApproved'] or m['visualReview'] or m['finalCapture'])
        path=corrected.manifest_path()
        self.assertEqual(path.name,'overview.json')
        self.assertEqual(path.parent.parent,corrected.Q/'112')

    def test_only_missing_glyph_changed(self):
        for lang in ('ko','en'):
            changed=[]
            for p in self.records:
                r=p['pose']
                old=original.captions(r,lang)
                new=corrected.captions(r,lang)
                self.assertEqual(new,tuple(s.replace(chr(8722),'-') for s in old))
                if old!=new:
                    changed.append(p['frame'])
                    self.assertIn('5',new[1])
                    self.assertIn('-',new[1])
                    self.assertIn('1',new[1])
                    self.assertIn('4',new[1])
            self.assertEqual(changed,list(range(62,71)))

    def test_single_line_for_all_ticks(self):
        for i in score.VIEWS:
            for tick in range(61):
                row=score.pose(i,tick)
                for lang in corrected.LANGS:
                    a,b=corrected.captions(row,lang)
                    self.assertNotIn(chr(8722),a+b)
        for text in ('two\nlines',chr(0xffff),'X'*100):
            with self.assertRaises(ValueError):
                corrected.validate(text)

    def test_strip_is_the_only_change(self):
        src=Image.new('RGB',(1080,1080),'white')
        for i in (61,62,70):
            r=self.records[i]
            for lang in corrected.LANGS:
                old=original.panel(src,r['pose'],r['trace'],lang)
                new=corrected.panel(src,r['pose'],r['trace'],lang)
                self.assertEqual(new.size,(984,984))
                for box in ((0,0,984,492),(0,552,984,984)):
                    self.assertEqual(old.crop(box).tobytes(),new.crop(box).tobytes())
                if i==61:
                    self.assertEqual(old.tobytes(),new.tobytes())
                else:
                    self.assertNotEqual(old.tobytes(),new.tobytes())
                    band=Image.new('RGB',(984,60),original.INK)
                    original.label(ImageDraw.Draw(band),(492,28),
                                   corrected.captions(r['pose'],lang)[1],36)
                    self.assertEqual(band.tobytes(),new.crop((0,492,984,552)).tobytes())

    def test_display_scale(self):
        tile=Image.new('RGB',(984,984),'white')
        phone=corrected.thumbnail(tile)
        self.assertEqual(phone.size,(375,375))
        self.assertEqual(phone.getpixel((12,145)),(0,0,0))
        self.assertEqual(phone.getpixel((23,145)),(255,255,255))
        with self.assertRaises(ValueError):
            corrected.thumbnail(phone)

    def test_input_drift_stops_before_decode(self):
        with patch.object(corrected,'TRACE_SHA','0'*64):
            with self.assertRaises(ValueError):
                corrected.checked_pilot()
        with patch.object(corrected,'CHECK_SHA','0'*64):
            with self.assertRaises(ValueError):
                corrected.checked_pilot()
        with patch.object(corrected,'sha',return_value='0'*64),patch.object(Image,'open') as decoder:
            with self.assertRaises(ValueError):
                corrected._sheets(self.records,False)
            decoder.assert_not_called()
        rec=self.records[62]
        with self.assertRaises(ValueError):
            corrected.panel(Image.new('RGB',(1080,1080)),rec['pose'],rec['trace'][::-1])
