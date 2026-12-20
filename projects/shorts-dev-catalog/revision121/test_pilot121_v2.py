"""CPU-only regression checks for the preserved first attempt and board orientation."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from revision121 import pilot121_v2 as pilot
from test_pilot121 import synthetic


class MarbleRevision(unittest.TestCase):
    def test_read_only_preflight_and_pins(self):
        with patch.object(pilot,'guard',side_effect=AssertionError), \
             patch.object(pilot,'reserve',side_effect=AssertionError), \
             patch.object(pilot,'write_once',side_effect=AssertionError), \
             patch.object(pilot.subprocess,'Popen',side_effect=AssertionError):
            key,cfg,settings,data=pilot.prepare()
            old,base,original_settings,original_data=pilot.original.prepare()
        self.assertEqual(old,pilot.PREVIOUS)
        self.assertNotEqual(old,key)
        self.assertEqual((settings,data),(original_settings,original_data))
        self.assertEqual((cfg['count'],cfg['gameplayIncluded']),(249,False))
        self.assertEqual(cfg['baseDriver'],base['driver'])
        self.assertEqual(cfg['previousAttempt'],pilot.ATTEMPT)
        self.assertEqual(set(cfg['unity']),set(base['unity'])|set(pilot.EXTRA))
        for name,checksum in cfg['unity'].items():
            self.assertEqual(pilot.sha(pilot.stage_file(name)),checksum)
        self.assertRaises(ValueError,pilot.stage_file,'../other.cs')
        self.assertEqual(key,pilot.digest(json.dumps(cfg,sort_keys=True).encode())[:16])
        with patch.object(pilot,'LOG','0'*64):
            self.assertRaises(AssertionError,pilot.check_previous,base)

    def test_actual_inversion_and_first_failure(self):
        with Image.open(pilot.FAILED/'00000.png') as im:
            self.assertRaises(ValueError,pilot.check_axis,im)
            self.assertEqual(im.getpixel((290,1079-141)),(53,87,106))
            self.assertEqual(im.getpixel((366,1079-815)),(248,156,69))
            for y in pilot.RAILS:
                self.assertEqual(im.getpixel((12,1079-y)),pilot.BRASS)
                self.assertNotEqual(im.getpixel((12,y)),pilot.BRASS)
        row=list(pilot.score.pilot())[2]
        self.assertEqual((row['id'],row['tick']),(6,60))
        self.assertEqual(pilot.score.marble(row,0),(pilot.score.SEATED,(366,738)))
        # Y=738 in screen space used to hit the back of the empty rack.
        wrong_y=1079-738
        self.assertGreater(min(abs(wrong_y-pilot.score.seat(row,n)[1]) for n in range(8)),45)

    def test_both_rails_required(self):
        im=Image.new('RGB',(1080,1080))
        for y in pilot.RAILS:
            self.assertRaises(ValueError,pilot.check_axis,im)
            im.putpixel((12,y),pilot.BRASS)
        pilot.check_axis(im)
        im.putpixel((12,1079-pilot.RAILS[0]),pilot.BRASS)
        self.assertRaises(ValueError,pilot.check_axis,im)

    def test_shader_diff_is_only_identity_and_vertical_projection(self):
        def code(name):
            return [l.strip() for l in pilot.stage_file(name).read_text('utf8').splitlines()
                    if l.strip() and not l.strip().startswith('//')]
        before=code('Marble121.shader')
        after=code('Marble121_v2.shader')
        self.assertEqual(sum(a!=b for a,b in zip(before,after,strict=True)),2)
        self.assertEqual(after,[l.replace('Hidden/Yamyam/Marble121','Hidden/Yamyam/Marble121_v2')
                                 .replace('1-p.y/540','p.y/540-1') for l in before])
        for y in range(1080):
            ndc=(y+.5)/540-1
            texture_row=int((1-ndc)*540)
            self.assertEqual(1079-texture_row,y)
        src=pilot.stage_file('Marble121_v2.cs').read_text('utf8')
        for token in ('RunV2()','Render(serial++,shot,mat,barrel,raw,png,path)',
                      'Root+"v2-"+key','Assets/Editor/Marble121_v2.shader',
                      'RenderTexture.active=old','rt.Release()'):
            self.assertIn(token,src)

    def test_all_original_trace_checks_preserved(self):
        self.assertIs(pilot.check_trace,pilot.original.check_trace)
        self.assertIs(pilot.pixels,pilot.original.pixels)
        for n,row in enumerate(pilot.score.pilot()):
            r=synthetic(row,n)
            pilot.check_trace(n,row,r)
            if row['id']==6:
                r['areas'][0]+=r['areas'][20]
                r['areas'][20]=0
                self.assertRaises(ValueError,pilot.check_trace,n,row,r)
            if row['id']==45:
                r['edge'].reverse()
                self.assertRaises(ValueError,pilot.check_trace,n,row,r)

    def test_readable_second_line_without_unavailable_math_glyphs(self):
        raw=Image.new('RGB',(1080,1080),(10,24,38))
        for cue,expected in ((39,'32,767 - 0 + 1'),(49,'약 24.41%'),(52,'약 18.31%')):
            s=pilot.score.pose(cue,60)
            r=synthetic(s)
            line=pilot.explanation(s,r)[1]
            self.assertIn(expected,line)
            self.assertLessEqual(pilot.guide.font(46).getlength(line),1004)
            actual=pilot.annotate(raw,s,r)
            before=pilot.guide.annotate(raw,s,r)
            box=(0,0,1080,978)
            self.assertEqual(actual.crop(box).tobytes(),before.crop(box).tobytes())
            self.assertNotEqual(actual.tobytes(),before.tobytes())


if __name__=='__main__':
    unittest.main()
