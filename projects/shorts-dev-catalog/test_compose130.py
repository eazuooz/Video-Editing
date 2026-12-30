"""Only synthetic pixels, clocks and lookup results. No media, files or encoder."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from PIL import Image,ImageChops

import compose130 as e
import test_clock130 as fixture


def difference(a,b):
    return ImageChops.difference(a,b).getbbox()


class Composer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = e.frames130.PLAN.read_bytes()
        plan = json.loads(source)
        result,audit,raw,takes,gate = fixture.fixture(plan)
        gate['voice'] = audit['voice'] = e.clock.digest(fixture.encode(result))
        gate['audit'] = e.clock.digest(fixture.encode(audit))
        cls.job,cls.rows,_ = e.clock.build(source,fixture.encode(result),fixture.encode(audit),raw,takes,gate)
        cls.mapping = [(j%180,f'{j:064x}') for j in range(len(cls.rows))]

    def setUp(self):
        self.src = Image.new('RGB',(1080,1080),(20,185,99))
        self.u,self.g = [],[]
        art = patch.object(e.cut,'cat',return_value=Image.new('RGBA',(159,159),'#f44164'))
        self.cat = art.start()
        self.addCleanup(art.stop)
        stub = patch.object(e.frames130,'resolve',return_value=self.mapping)
        self.look = stub.start()
        self.addCleanup(stub.stop)
        self.editor = e.Composer(self.job,self.rows,unity=self.unity,game=self.game)

    def unity(self,*args):
        self.u.append(args)
        return self.src

    def game(self,*args):
        self.g.append(args)
        return self.src

    def test_locked_copy_fits_113_layout(self):
        self.assertLessEqual(e.cut.font(60).getlength(e.TITLE[0]),884)
        self.assertLessEqual(e.cut.font(51).getlength(e.TITLE[1]),884)
        for s in e.PROMPTS.values():
            self.assertLessEqual(e.cut.font(41).getlength(s),884)
        for c in self.job['cues']:
            line,z,w = e.cut.subtitle_lines(c['ko'],e.BREAKS.get(c['id']))
            self.assertEqual(' '.join(line),c['ko'])
            self.assertEqual(z,49)
            self.assertLessEqual(w,419)
            if c['id']==25:
                self.assertEqual(line,['구십 센티미터,','불빛 너비의 한 배 반이죠.'])
        self.assertTrue(set(e.REACTIONS.values())<={'puzzled','realize','relief'})

    def test_pair_and_single_frames_use_same_v3_caption_and_art(self):
        c = self.job['cues'][1]
        n = c['captionStart']
        stack = self.editor.pair(n)
        self.assertEqual(stack.size,(1080,2160))
        self.assertEqual(stack.mode,'RGB')
        self.cat.assert_called_once_with('puzzled')
        clean = self.editor.frame(n,captioned=False)
        subbed = self.editor.frame(n)
        self.assertEqual(clean.size,subbed.size)
        self.assertEqual(clean.size,(1080,1920))
        self.assertIsNone(difference(stack.crop(e.CLEAN),clean))
        self.assertIsNone(difference(e.cut.captioned(stack),subbed))
        self.assertEqual(clean.getpixel((540,1430)),(244,65,100))
        self.assertEqual(clean.crop((0,1480,1080,1720)).getbbox(),None)
        left,top,right,bottom = difference(clean,subbed)
        self.assertTrue(110<left<540<right<970 and 1480<top<bottom<1720)
        self.assertFalse(self.u)
        self.look.assert_called_once()

    def test_natural_silence_has_no_caption_or_stale_tile(self):
        c = self.job['cues'][0]
        for n in [c['start'],c['captionStart']-1,c['captionEnd'],c['start']+c['count']-1]:
            self.assertIsNone(self.editor.pair(n).crop(e.TILE).getbbox())
        for n in [c['captionStart'],c['captionEnd']-1]:
            self.assertIsNotNone(self.editor.pair(n).crop(e.TILE).getbbox())

    def test_all_games_use_exact_source_clock_and_entire_square(self):
        self.src.paste('red',(0,0,1080,12))
        self.src.paste('blue',(1068,0,1080,1080))
        for shot in self.job['shots']:
            if 'window' not in shot:
                continue
            for i in shot['cues']:
                c = self.job['cues'][i-1]
                n = c['start']
                f = self.editor.frame(n,captioned=False)
                self.assertEqual(self.g[-1],(shot['window'],shot['sourceFirst']+n-shot['start'],c['sourcePts'][0]))
                self.assertEqual(f.getpixel((540,399)),(255,0,0))
                self.assertEqual(f.getpixel((1029,800)),(0,0,255))
                self.assertEqual(f.getpixel((47,700)),(0,0,0))
                self.assertEqual(f.getpixel((1032,700)),(0,0,0))
                self.assertEqual(f.getpixel((48,1379)),(20,185,99))
                self.assertEqual(f.getpixel((48,1380)),(0,0,0))
        self.assertEqual(len(self.g),6)
        self.assertFalse(self.u)

    def test_unity_pose_and_guide_identical_in_both_outputs(self):
        c = self.job['cues'][36]
        n = c['changes']['frame']
        k = c['views'][n-c['start']][2]
        row = self.rows[k]
        self.assertEqual((row['id'],row['tick']),(37,30))
        f = self.editor.pair(n)
        self.assertEqual(self.u,[self.mapping[k]])
        expected = e.guide130.panel(self.src,row).resize((984,984),Image.Resampling.LANCZOS)
        for image in [f.crop(e.CLEAN),e.cut.captioned(f)]:
            self.assertIsNone(difference(image.crop(e.PANEL),expected))
        self.assertEqual(self.src.getbbox(),(0,0,1080,1080))
        self.assertEqual(self.src.getpixel((50,50)),(20,185,99))
        self.assertFalse(self.g)

    def test_changed_clock_or_artwork_request_rejected(self):
        for field in ['source','slot','text','timing','order','audio','gate']:
            job = deepcopy(self.job)
            first = job['cues'][0]
            if field=='source':
                first['sourcePts'][0] += 256
            elif field=='slot':
                job['cues'][2]['views'][0][1] = -1
            elif field=='text':
                first['ko'] += '?'
            elif field=='timing':
                first['captionEnd'] += 1
            elif field=='order':
                job['scoreSha'] = '0'*64
            elif field=='audio':
                first['sourceAudio'] = True
            else:
                job['gate']['holds'] = ['noise']
            with self.subTest(field=field),self.assertRaises(ValueError):
                e.Composer(job,self.rows,unity=self.unity,game=self.game)
        self.look.assert_called_once()
        self.assertFalse(self.u or self.g)

    def test_wrong_dimensions_mode_and_global_time(self):
        for n in (-1,True,3.5,self.job['frames']):
            with self.assertRaisesRegex(ValueError,'Frame out of range'):
                self.editor.pair(n)
        self.assertFalse(self.u or self.g)
        for mode,size in [('RGB',(984,984)),('RGB',(1920,1080)),('RGBA',(1080,1080))]:
            self.src = Image.new(mode,size)
            with self.assertRaisesRegex(ValueError,'RGB 1080'):
                self.editor.pair(0)


if __name__=='__main__':
    unittest.main()
